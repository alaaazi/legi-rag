-- Rôles fournis par Supabase. Créés ici, sans droit de connexion, si la base est un Postgres ordinaire.
do $$
begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated nologin; end if;
end $$;
