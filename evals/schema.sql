-- The eval history. Applied at the start of every recording run, so each statement must be safe to repeat.

create table if not exists eval_run (
    id uuid primary key default gen_random_uuid(),
    started_at timestamptz not null default now(),
    git_commit text not null,
    git_dirty boolean not null,
    model text not null,
    judge_model text not null,
    repeats integer not null,
    usd_inr numeric,
    rate_date date
);

create table if not exists case_run (
    id uuid primary key default gen_random_uuid(),
    run_id uuid not null references eval_run (id),
    recorded_at timestamptz not null default now(),
    skill text not null,
    skill_hash text not null,
    case_name text not null,
    case_hash text not null,
    repeat integer not null,
    passed boolean not null,
    error text not null default '',
    answer text,
    input_tokens bigint not null,
    cache_write_tokens bigint not null,
    cache_read_tokens bigint not null,
    output_tokens bigint not null,
    cost_usd numeric not null,
    cost_inr numeric,
    duration_s double precision not null,
    detail jsonb not null
);

create index if not exists case_run_by_skill on case_run (skill, case_name, skill_hash);
create index if not exists case_run_by_run on case_run (run_id);
