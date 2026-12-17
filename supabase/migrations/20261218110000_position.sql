-- Explicit display order inside a folder (null = after ordered items, by upload time).
alter table public.nodes add column position integer;
create index nodes_parent_position_idx on public.nodes(parent_id, position);
