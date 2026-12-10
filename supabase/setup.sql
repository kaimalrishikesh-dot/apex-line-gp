-- Apex Line GP: player accounts, saved progress and world leaderboards.
-- Paste this whole file into Supabase → SQL Editor → New query, and press Run. Running it again is safe.
--
-- How it is protected: the tables cannot be read or changed directly with the public (publishable) key.
-- Everything goes through the functions below, which check the player's session token.
-- Passwords are stored only as bcrypt hashes; session tokens only as SHA-256 hashes.

create extension if not exists pgcrypto with schema extensions;

create table if not exists public.players (
  id          uuid primary key default gen_random_uuid(),
  username    text not null,
  pass_hash   text not null,
  progress    jsonb not null default '{}'::jsonb,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  constraint username_ok check (username ~ '^[A-Za-z0-9_.-]{3,14}$')
);
create unique index if not exists players_username_key on public.players (lower(username));

create table if not exists public.sessions (
  token_hash  text primary key,
  player_id   uuid not null references public.players(id) on delete cascade,
  created_at  timestamptz not null default now(),
  last_used   timestamptz not null default now()
);
create index if not exists sessions_player on public.sessions (player_id);

create table if not exists public.laps (
  id          bigint generated always as identity primary key,
  player_id   uuid not null references public.players(id) on delete cascade,
  track       smallint not null check (track between 0 and 15),
  wet         boolean not null,
  assists     boolean not null,
  lap_ms      integer not null check (lap_ms between 20000 and 900000),
  tyre        smallint,
  livery      smallint,
  created_at  timestamptz not null default now()
);
-- car class: 0 single-seater, 1 Le Mans prototype, 2 GT (added after the first version, so it is added here if missing)
alter table public.laps add column if not exists car smallint not null default 0;
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'laps_car_check') then
    alter table public.laps add constraint laps_car_check check (car between 0 and 7);
  end if;
end $$;
create index if not exists laps_board_v2 on public.laps (car, track, wet, lap_ms);
create index if not exists laps_player_v2 on public.laps (player_id, car, track, wet);

create table if not exists public.login_fails (
  username    text primary key,
  n           integer not null default 0,
  last        timestamptz not null default now()
);

alter table public.players     enable row level security;
alter table public.sessions    enable row level security;
alter table public.laps        enable row level security;
alter table public.login_fails enable row level security;
-- no policies on purpose: only the functions below (which run as the owner) can touch the tables
revoke all on public.players, public.sessions, public.laps, public.login_fails from anon, authenticated;

-- ---------- helpers (not callable from the game) ----------
create or replace function public._hash(p text) returns text
language sql immutable set search_path = public, extensions
as $$ select encode(digest(p, 'sha256'), 'hex') $$;

create or replace function public._player(p_token text) returns uuid
language plpgsql security definer set search_path = public, extensions
as $$
declare pid uuid;
begin
  update sessions set last_used = now()
   where token_hash = _hash(coalesce(p_token, '')) and last_used > now() - interval '180 days'
  returning player_id into pid;
  if pid is null then raise exception 'You are signed out. Please sign in again.'; end if;
  return pid;
end $$;

create or replace function public._session(p_player uuid) returns text
language plpgsql security definer set search_path = public, extensions
as $$
declare tok text := encode(gen_random_bytes(32), 'hex');
begin
  insert into sessions (token_hash, player_id) values (_hash(tok), p_player);
  delete from sessions where player_id = p_player and last_used < now() - interval '180 days';
  return tok;
end $$;

-- ---------- accounts ----------
create or replace function public.sign_up(p_username text, p_password text) returns json
language plpgsql security definer set search_path = public, extensions
as $$
declare pid uuid; u text := btrim(coalesce(p_username, ''));
begin
  if u !~ '^[A-Za-z0-9_.-]{3,14}$' then
    raise exception 'Usernames are 3 to 14 letters, numbers, dots, dashes or underscores.'; end if;
  if char_length(coalesce(p_password, '')) not between 6 and 72 then
    raise exception 'Passwords need 6 to 72 characters.'; end if;
  if exists (select 1 from players where lower(username) = lower(u)) then
    raise exception 'That username is taken. Try another one.'; end if;
  insert into players (username, pass_hash) values (u, crypt(p_password, gen_salt('bf', 10))) returning id into pid;
  return json_build_object('token', _session(pid), 'username', u, 'progress', '{}'::json);
end $$;

create or replace function public.sign_in(p_username text, p_password text) returns json
language plpgsql security definer set search_path = public, extensions
as $$
declare p players; u text := lower(btrim(coalesce(p_username, ''))); f login_fails;
begin
  select * into f from login_fails where username = u;
  if f.n >= 5 and f.last > now() - interval '5 minutes' then
    raise exception 'Too many wrong passwords. Wait 5 minutes and try again.'; end if;
  select * into p from players where lower(username) = u;
  if p.id is null or p.pass_hash <> crypt(coalesce(p_password, ''), p.pass_hash) then
    insert into login_fails (username, n, last) values (u, 1, now())
      on conflict (username) do update
      set n = case when login_fails.last < now() - interval '5 minutes' then 1 else login_fails.n + 1 end, last = now();
    perform pg_sleep(0.4);
    raise exception 'Wrong username or password.';
  end if;
  delete from login_fails where username = u;
  return json_build_object('token', _session(p.id), 'username', p.username, 'progress', p.progress);
end $$;

create or replace function public.sign_out(p_token text) returns void
language sql security definer set search_path = public, extensions
as $$ delete from sessions where token_hash = _hash(coalesce(p_token, '')) $$;

create or replace function public.delete_account(p_token text, p_password text) returns void
language plpgsql security definer set search_path = public, extensions
as $$
declare pid uuid := _player(p_token); h text;
begin
  select pass_hash into h from players where id = pid;
  if h <> crypt(coalesce(p_password, ''), h) then raise exception 'Wrong password.'; end if;
  delete from players where id = pid;   -- sessions and laps go with it
end $$;

-- ---------- saved progress ----------
create or replace function public.get_progress(p_token text) returns json
language plpgsql security definer set search_path = public, extensions
as $$
declare pid uuid := _player(p_token); r json;
begin
  select json_build_object('username', username, 'progress', progress) into r from players where id = pid;
  return r;
end $$;

create or replace function public.save_progress(p_token text, p_progress jsonb) returns void
language plpgsql security definer set search_path = public, extensions
as $$
declare pid uuid := _player(p_token);
begin
  if p_progress is null or jsonb_typeof(p_progress) <> 'object' or pg_column_size(p_progress) > 65536 then
    raise exception 'Progress data is not valid.'; end if;
  update players set progress = p_progress, updated_at = now() where id = pid;
end $$;

-- ---------- leaderboards ----------
drop function if exists public.post_lap(text, int, boolean, boolean, int, int, int);
create or replace function public.post_lap(p_token text, p_track int, p_wet boolean, p_assists boolean,
                                           p_lap_ms int, p_tyre int default null, p_livery int default null, p_car int default 0) returns json
language plpgsql security definer set search_path = public, extensions
as $$
declare pid uuid := _player(p_token); prev int; rk int;
begin
  if (select count(*) from laps where player_id = pid and created_at > now() - interval '1 hour') >= 120 then
    raise exception 'Too many laps posted. Try again later.'; end if;
  select min(lap_ms) into prev from laps where player_id = pid and car = p_car and track = p_track and wet = p_wet and assists = p_assists;
  if prev is null or p_lap_ms < prev then
    insert into laps (player_id, car, track, wet, assists, lap_ms, tyre, livery)
    values (pid, p_car, p_track, p_wet, p_assists, p_lap_ms, p_tyre, p_livery);
  end if;
  select 1 + count(*) into rk from (
    select player_id, min(lap_ms) b from laps where car = p_car and track = p_track and wet = p_wet group by player_id) t
   where t.b < least(p_lap_ms, coalesce(prev, p_lap_ms)) and t.player_id <> pid;
  return json_build_object('rank', rk, 'best', least(p_lap_ms, coalesce(prev, p_lap_ms)), 'improved', prev is null or p_lap_ms < prev);
end $$;

drop function if exists public.leaderboard(int, boolean, boolean, int, text);
create or replace function public.leaderboard(p_track int, p_wet boolean, p_no_assists boolean default false,
                                              p_limit int default 50, p_token text default null, p_car int default 0)
returns table (rank int, username text, lap_ms int, assists boolean, tyre smallint, livery smallint, set_at timestamptz, me boolean)
language plpgsql security definer set search_path = public, extensions
as $$
declare pid uuid;
begin
  if p_token is not null then
    select player_id into pid from sessions where token_hash = _hash(p_token);
  end if;
  return query
  with best as (
    select distinct on (l.player_id) l.player_id, l.lap_ms, l.assists, l.tyre, l.livery, l.created_at
      from laps l
     where l.car = p_car and l.track = p_track and l.wet = p_wet and (not p_no_assists or not l.assists)
     order by l.player_id, l.lap_ms, l.created_at),
  ranked as (
    select (row_number() over (order by b.lap_ms, b.created_at))::int rk, b.* from best b)
  select r.rk, p.username, r.lap_ms, r.assists, r.tyre, r.livery, r.created_at, (r.player_id = pid)
    from ranked r join players p on p.id = r.player_id
   where r.rk <= least(greatest(p_limit, 1), 100) or r.player_id = pid
   order by r.rk;
end $$;

-- the game may call only these
revoke execute on function public._hash(text), public._player(text), public._session(uuid) from public, anon, authenticated;
revoke execute on function public.sign_up(text, text), public.sign_in(text, text), public.sign_out(text),
  public.delete_account(text, text), public.get_progress(text), public.save_progress(text, jsonb),
  public.post_lap(text, int, boolean, boolean, int, int, int, int), public.leaderboard(int, boolean, boolean, int, text, int) from public;
grant execute on function public.sign_up(text, text), public.sign_in(text, text), public.sign_out(text),
  public.delete_account(text, text), public.get_progress(text), public.save_progress(text, jsonb),
  public.post_lap(text, int, boolean, boolean, int, int, int, int), public.leaderboard(int, boolean, boolean, int, text, int) to anon, authenticated;
