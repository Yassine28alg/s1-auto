-- S1 Auto: shared course library with review-before-publish

create table public.admins (
  user_id uuid primary key references auth.users(id) on delete cascade
);

create table public.nodes (
  id           uuid primary key default gen_random_uuid(),
  parent_id    uuid references public.nodes(id) on delete cascade,
  name         text not null check (char_length(name) between 1 and 120),
  kind         text not null check (kind in ('folder', 'file')),
  storage_path text,
  mime         text,
  size         bigint,
  status       text not null default 'pending' check (status in ('pending', 'published')),
  contributor  text check (char_length(contributor) <= 60),
  note         text check (char_length(note) <= 300),
  created_at   timestamptz not null default now(),
  check ((kind = 'file') = (storage_path is not null))
);
create index nodes_parent_idx on public.nodes(parent_id);
create index nodes_status_idx on public.nodes(status);

create or replace function public.is_admin()
returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.admins where user_id = auth.uid());
$$;

alter table public.admins enable row level security;
alter table public.nodes  enable row level security;

create policy "admins see themselves" on public.admins
  for select using (user_id = auth.uid());

create policy "everyone reads published" on public.nodes
  for select using (status = 'published' or public.is_admin());

create policy "anyone contributes pending" on public.nodes
  for insert to anon, authenticated
  with check (
    (status = 'pending'
     and (storage_path is null or storage_path like 'u/%'))
    or public.is_admin()
  );

create policy "admin updates" on public.nodes
  for update using (public.is_admin()) with check (public.is_admin());

create policy "admin deletes" on public.nodes
  for delete using (public.is_admin());

-- A contributor sees their own pending items by the ids their browser remembers.
create or replace function public.my_pending(ids uuid[])
returns setof public.nodes language sql stable security definer set search_path = public as $$
  select * from public.nodes where id = any(ids[1:300]) and status = 'pending';
$$;

-- Publish a node together with its pending ancestors and, for a folder, everything inside it.
create or replace function public.approve_node(nid uuid)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not allowed'; end if;
  with recursive up as (
    select id, parent_id from public.nodes where id = nid
    union all
    select n.id, n.parent_id from public.nodes n join up on n.id = up.parent_id
  ), down as (
    select id from public.nodes where id = nid
    union all
    select n.id from public.nodes n join down on n.parent_id = down.id
  )
  update public.nodes set status = 'published'
   where id in (select id from up union select id from down);
end $$;

-- All storage paths under a node (admin, before deleting it).
create or replace function public.subtree_paths(nid uuid)
returns setof text language sql stable security definer set search_path = public as $$
  with recursive down as (
    select id, storage_path from public.nodes where id = nid
    union all
    select n.id, n.storage_path from public.nodes n join down on n.parent_id = down.id
  )
  select storage_path from down where storage_path is not null and public.is_admin();
$$;

revoke all on function public.approve_node(uuid) from public, anon;
grant execute on function public.approve_node(uuid) to authenticated;
grant execute on function public.my_pending(uuid[]) to anon, authenticated;
grant execute on function public.subtree_paths(uuid) to authenticated;

-- Storage: public-read bucket; contributors upload only under u/, admin anywhere.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('s1auto', 's1auto', true, 26214400, array[
  'image/jpeg','image/png','image/webp','image/gif','image/heic',
  'application/pdf','text/plain','application/zip','video/mp4',
  'application/msword','application/vnd.ms-powerpoint','application/vnd.ms-excel',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  'application/vnd.openxmlformats-officedocument.presentationml.presentation',
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
]);

create policy "anyone uploads to u/" on storage.objects
  for insert to anon, authenticated
  with check (bucket_id = 's1auto' and (storage.foldername(name))[1] = 'u');

create policy "admin uploads anywhere" on storage.objects
  for insert to authenticated
  with check (bucket_id = 's1auto' and public.is_admin());

create policy "admin deletes files" on storage.objects
  for delete to authenticated
  using (bucket_id = 's1auto' and public.is_admin());

create policy "admin reads file rows" on storage.objects
  for select to authenticated
  using (bucket_id = 's1auto' and public.is_admin());
