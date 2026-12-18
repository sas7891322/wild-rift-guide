create table public.premium_access(user_id uuid primary key references auth.users(id) on delete cascade,expires_at timestamptz not null check(isfinite(expires_at)));
alter table public.premium_access enable row level security;
revoke all on public.premium_access from public,anon,authenticated;
grant select on public.premium_access to authenticated;
create policy own_access on public.premium_access for select to authenticated using ((select auth.uid())=user_id);
create view public.my_premium with (security_invoker=true) as select expires_at,now() as checked_at from public.premium_access where user_id=(select auth.uid()) and expires_at>now();
revoke all on public.my_premium from public,anon,authenticated;
grant select on public.my_premium to authenticated;
