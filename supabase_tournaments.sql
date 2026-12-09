-- NOVA Tournament Leaderboard
-- Run this entire script in Supabase Dashboard > SQL Editor.

create table if not exists public.tournament_leaderboard (
    id bigint generated always as identity primary key,
    user_id uuid not null references auth.users(id) on delete cascade,
    display_name text not null check (char_length(display_name) between 1 and 24),
    year_level text not null,
    event_name text not null,
    score integer not null check (score >= 0),
    total integer not null check (total > 0),
    elapsed_seconds integer not null check (elapsed_seconds >= 0),
    completed_at timestamptz not null default now()
);

alter table public.tournament_leaderboard enable row level security;

-- Learners can submit only rows belonging to their own account.
drop policy if exists "Learners submit their own tournament results" on public.tournament_leaderboard;
create policy "Learners submit their own tournament results"
on public.tournament_leaderboard
for insert
to authenticated
with check (auth.uid() = user_id);

grant insert on public.tournament_leaderboard to authenticated;
grant usage, select on sequence public.tournament_leaderboard_id_seq to authenticated;

-- Return only public leaderboard fields. Account IDs and emails are never returned.
create or replace function public.get_tournament_leaderboard(
    p_year_level text,
    p_event_name text default null
)
returns table (
    display_name text,
    year_level text,
    event_name text,
    score integer,
    total integer,
    elapsed_seconds integer,
    completed_at timestamptz
)
language sql
security definer
set search_path = public, pg_temp
as $$
    select
        best.display_name,
        best.year_level,
        best.event_name,
        best.score,
        best.total,
        best.elapsed_seconds,
        best.completed_at
    from (
        select distinct on (t.user_id, t.event_name)
            t.user_id,
            t.display_name,
            t.year_level,
            t.event_name,
            t.score,
            t.total,
            t.elapsed_seconds,
            t.completed_at
        from public.tournament_leaderboard as t
        where t.year_level = p_year_level
          and (p_event_name is null or t.event_name = p_event_name)
        order by
            t.user_id,
            t.event_name,
            (t.score::numeric / nullif(t.total, 0)) desc,
            t.score desc,
            t.elapsed_seconds asc,
            t.completed_at asc
    ) as best
    order by
        (best.score::numeric / nullif(best.total, 0)) desc,
        best.score desc,
        best.elapsed_seconds asc,
        best.completed_at asc
    limit 100;
$$;

revoke all on function public.get_tournament_leaderboard(text, text) from public;
grant execute on function public.get_tournament_leaderboard(text, text) to authenticated;
