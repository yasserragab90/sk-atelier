-- SK ATELIER — schéma de la base du panneau.
-- À coller une seule fois dans Supabase : Dashboard → SQL Editor → New query → Run.
-- Le script est idempotent : on peut le relancer sans rien perdre.

create extension if not exists pgcrypto;

-- ------------------------------------------------------------------ site
-- Une seule ligne (id = 'sk') : les coordonnées et les textes courts que le
-- panneau modifie, plus les deux blocs que le panneau ne touche pas mais que
-- le build a besoin de retrouver (portfolio, site).
create table if not exists public.site (
  id              text primary key default 'sk' check (id = 'sk'),
  email           text not null default '',
  instagram       text not null default '',
  primary_contact text not null default 'tunisie',
  contacts        json not null default '{}',
  markets         json not null default '{}',
  address         json not null default '{}',
  tagline         json not null default '{}',
  portfolio       json not null default '{}',
  build           json not null default '{}',
  updated_at      timestamptz not null default now(),
  updated_by      text
);

-- --------------------------------------------------------------- projets
create table if not exists public.projects (
  id         uuid primary key default gen_random_uuid(),
  slug       text not null unique,
  position   integer not null default 0,
  hidden     boolean not null default false,
  has_card   boolean not null default true,
  type       text not null default 'concept3d'
             check (type in ('interieur', 'commercial', 'concept3d', 'execution', 'architecture')),
  status     text not null default 'concept' check (status in ('concept', 'realise')),
  card_img   text,
  card_w     integer,
  card_h     integer,
  card_cats  text[] not null default '{}',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists projects_order on public.projects (position, created_at);

-- Une ligne par langue. `page` garde l'objet de page tel que le build le lit :
-- c'est un document, pas des colonnes, parce que la prose et la galerie des
-- projets écrites à la main ne doivent jamais être réécrites par un formulaire.
create table if not exists public.project_texts (
  project_id uuid not null references public.projects (id) on delete cascade,
  lang       text not null check (lang in ('fr', 'en', 'ar')),
  label      text,
  title      text,
  text       text,
  alt        text,
  page       json not null default '{}',
  primary key (project_id, lang)
);

-- Une ligne par écriture : c'est l'écran « derniers changements » et c'est
-- aussi ce qui rend l'annulation possible. `snapshot` garde l'état d'avant.
create table if not exists public.revisions (
  id       bigserial primary key,
  at       timestamptz not null default now(),
  actor    text,
  action   text not null,
  message  text not null,
  slug     text,
  snapshot json not null
);
create index if not exists revisions_recent on public.revisions (at desc);

-- ------------------------------------------------------------ horodatage
create or replace function public.touch() returns trigger
language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end $$;

drop trigger if exists projects_touch on public.projects;
create trigger projects_touch before update on public.projects
  for each row execute function public.touch();

drop trigger if exists site_touch on public.site;
create trigger site_touch before update on public.site
  for each row execute function public.touch();

-- ------------------------------------------------------------------- RLS
-- Personne hors connexion ne lit ni n'écrit quoi que ce soit : la clé publique
-- (anon) seule ne donne aucun accès. Le site, lui, ne parle jamais à la base :
-- c'est le job de synchronisation qui lit, avec la clé service, côté serveur.
alter table public.site          enable row level security;
alter table public.projects      enable row level security;
alter table public.project_texts enable row level security;
alter table public.revisions     enable row level security;

do $$
declare t text;
begin
  foreach t in array array['site', 'projects', 'project_texts', 'revisions'] loop
    execute format('drop policy if exists "%s_signed_in" on public.%I', t, t);
    execute format('create policy "%s_signed_in" on public.%I for all to authenticated using (true) with check (true)', t, t);
  end loop;
end $$;

grant usage on schema public to anon, authenticated;
grant select, insert, update, delete on all tables in schema public to authenticated;
grant usage, select on all sequences in schema public to authenticated;

-- --------------------------------------------------------------- stockage
-- Le schéma « storage » n'existe que chez Supabase. Tout ce bloc est donc
-- facultatif : si la création du bucket ou des politiques ne passe pas, le
-- reste du script tient quand même, et il suffit de refaire les politiques à
-- la main depuis Storage -> Policies.
do $$
begin
  insert into storage.buckets (id, name, public)
  values ('photos', 'photos', false)
  on conflict (id) do nothing;

  drop policy if exists "photos_signed_in_read"   on storage.objects;
  drop policy if exists "photos_signed_in_write"  on storage.objects;
  drop policy if exists "photos_signed_in_update" on storage.objects;
  drop policy if exists "photos_signed_in_delete" on storage.objects;

  create policy "photos_signed_in_read" on storage.objects
    for select to authenticated using (bucket_id = 'photos');
  create policy "photos_signed_in_write" on storage.objects
    for insert to authenticated with check (bucket_id = 'photos');
  create policy "photos_signed_in_update" on storage.objects
    for update to authenticated using (bucket_id = 'photos') with check (bucket_id = 'photos');
  create policy "photos_signed_in_delete" on storage.objects
    for delete to authenticated using (bucket_id = 'photos');
exception when others then
  raise notice 'stockage non configuré ici (%), à refaire depuis Storage -> Policies', sqlerrm;
end $$;

-- ------------------------------------------------------------- la ligne site
insert into public.site (id) values ('sk') on conflict (id) do nothing;

-- ------------------------------------------------------------ vérification
-- Une seule ligne en retour : les quatre tables existent, RLS est bien
-- allumée sur chacune, et la base est encore vide.
select
  (select count(*) from public.projects)       as projets,
  (select count(*) from public.project_texts)  as textes,
  (select count(*) from public.site)           as lignes_site,
  (select bool_and(c.relrowsecurity) from pg_class c
     where c.oid in ('public.site'::regclass, 'public.projects'::regclass,
                     'public.project_texts'::regclass, 'public.revisions'::regclass)) as rls_partout;
