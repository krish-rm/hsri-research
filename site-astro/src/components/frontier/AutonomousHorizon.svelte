<script lang="ts">
  export interface CycleRecord {
    cycle_id: string;
    timestamp_utc: string;
    date: string;
    mode: string;
    track: string;
    tier: string;
    hypothesis: string;
    mutation_summary: string;
    metric_delta?: Record<string, number>;
    verdict: string;
    rejection_category: string;
    failure_reason?: string;
    artifacts?: string[];
    quota_usage?: {
      model?: string;
      requests_used?: number;
      input_tokens_used?: number;
      output_tokens_used?: number;
      retries_429?: number;
    };
  }

  export interface StatusSummary {
    configured_mode: string;
    total_cycles: number;
    accepted_count: number;
    pr_opened_count: number;
    dry_run_count: number;
    rejected_verification_count: number;
    rejected_skeptic_count?: number;
    rejected_quota_count: number;
    consecutive_verification_failures: number;
    rejection_streak?: number;
    stagnation_warning?: boolean;
    ledger_chain_valid?: boolean;
    circuit_breaker_threshold: number;
    circuit_breaker_tripped: boolean;
    latest_cycle: CycleRecord | null;
  }

  export interface BaselineBenchmarkPayload {
    archetype_key: string;
    held_out_suite_size: number;
    evolved_blue: {
      mean_auc_health: number;
      mean_t_half_hours: number;
      worst_t_half_hours: number;
    };
    baselines: Record<string, {
      mean_auc_health: number;
      mean_t_half_hours: number;
      worst_t_half_hours: number;
    }>;
    best_baseline_name: string;
    margin_over_best_baseline_auc: number;
    beats_all_baselines: boolean;
  }

  export interface CruciblePoint {
    hour: number;
    leontief_composite: number;
    linear_composite: number;
    weakest_link: string;
  }

  export interface CruciblePayload {
    archetype_key: string;
    archetype_name: string;
    cumulative_generations?: number;
    league_size?: number;
    metrics: {
      baseline_t_half_hours: number;
      red_attack_t_half_hours: number;
      blue_defended_t_half_hours: number;
      blue_worst_case_league_t_half_hours?: number;
      cascade_compression_hours: number;
      defense_recovery_hours: number;
      baseline_day14_residual: number;
      red_attack_day14_residual: number;
      blue_defended_day14_residual: number;
    };
    discovered_red_policy?: {
      shocks: Array<{ hour: number; subsystem: string; severity: number }>;
    };
    discovered_blue_policy?: {
      buffer_bonus_hours: Record<string, number>;
      airgap_hour: number;
    };
    trajectories: {
      baseline: CruciblePoint[];
      red_attack: CruciblePoint[];
      blue_defended: CruciblePoint[];
    };
  }

  export interface TippingPointPayload {
    archetype_key: string;
    cliff_airgap_hour: number;
    best_t_half_hours: number;
    worst_t_half_hours: number;
    sweep: Array<{
      airgap_hour: number;
      t_half_crossing_hours: number;
      day_14_residual: number;
    }>;
  }

  export interface AuditPayload {
    headline_finding: string;
    countries: Array<{
      iso: string;
      baseline_leontief: number;
      bottleneck_pillar: string;
      strongest_pillar: string;
      goodhart_divergence: number;
      naive_gaming_leontief_gain: number;
      optimal_leontief_gain: number;
      bottleneck_leverage_ratio: number;
    }>;
  }

  export interface DispatchSummary {
    fileName: string;
    date: string;
    excerpt: string;
  }

  export interface TierBProposalItem {
    proposal_id: string;
    date: string;
    branch_name: string;
    module_rel_path: string;
    test_rel_path: string;
    summary: string;
    verification_passed: boolean;
    kind?: string;
    spec_id?: string;
  }

  export interface FindingCardItem {
    card_id: string;
    stage: string;
    stage_name: string;
    provenance_class: string;
    status: string;
    title: string;
    claim: string;
    falsification_criteria: string;
  }

  export interface DecouplingDrillItem {
    drill_id: string;
    inject_ref: string;
    target_subsystem: string;
    trigger_window: string;
    severity_signal: string;
    operator_steps: string[];
    verification_check: string;
  }

  export interface FindingsPayload {
    cycle_id: string;
    date: string;
    highest_verified_stage: string;
    s2_empirical_gate_open: boolean;
    finding_cards: FindingCardItem[];
    decoupling_drills: DecouplingDrillItem[];
  }

  export interface CalibrationPayload {
    scored_forecasts_count: number;
    mean_brier_score: number | null;
    mean_threat_mae: number | null;
    observed_telemetry: {
      master_precursor_threat_score: number;
      cors_rating: number;
      wedge_ratio: number;
      hptg: number;
      human_parseability: number;
    };
  }

  export interface PlaybookDirective {
    directive_id: string;
    domain: string;
    priority: string;
    title: string;
    discovered_evidence: string;
    institutional_action: string;
    citizen_action: string;
  }

  export interface PlaybookPayload {
    cycle_id: string;
    date: string;
    cumulative_self_play_generations: number;
    league_size: number;
    directives: PlaybookDirective[];
  }

  export interface CrucibleV2Payload {
    archetype_key: string;
    rollouts_used: number;
    es_cvar_auc: number;
    held_out_exploitability: number;
    best_heuristic_name: string;
    best_heuristic_exploitability: number;
    exploitability_reduction_vs_heuristic: number;
    beats_all_heuristics_on_exploitability: boolean;
    common_cause_min_health: number;
    dyn_a_vs_dyn_b: {
      dyn_a_auc: number;
      dyn_b_auc: number;
      dyn_a_t_half_hours: number;
      dyn_b_t_half_hours: number;
    };
    nash_league: {
      nash_game_value_auc: number;
    };
    qd_archive_summary: {
      complexity_level: number;
      archive_cells_filled: number;
    };
  }

  export interface OnlineCalibrationPayload {
    resolved_windows: number;
    mean_brier_ensemble: number | null;
    bss_vs_climatology: number | null;
    bss_vs_persistence: number | null;
    skill_verdict: string;
    expert_weights: Record<string, number>;
  }

  export let status: StatusSummary;
  export let ledger: CycleRecord[] = [];
  export let crucible: CruciblePayload | null = null;
  export let crucibleV2: CrucibleV2Payload | null = null;
  export let tipping: TippingPointPayload | null = null;
  export let audit: AuditPayload | null = null;
  export let baselineBenchmark: BaselineBenchmarkPayload | null = null;
  export let calibration: CalibrationPayload | null = null;
  export let onlineCalibration: OnlineCalibrationPayload | null = null;
  export let playbook: PlaybookPayload | null = null;
  export let findings: FindingsPayload | null = null;
  export let dispatches: DispatchSummary[] = [];
  export let proposals: TierBProposalItem[] = [];

  let ledgerFilter: 'all' | 'accepted' | 'rejected' | 'quota' = 'all';

  $: reversedLedger = [...ledger].reverse();
  $: filteredLedger = reversedLedger.filter((item) => {
    if (ledgerFilter === 'accepted') return item.verdict === 'ACCEPTED' || item.verdict === 'PR_OPENED';
    if (ledgerFilter === 'rejected') {
      return item.verdict === 'REJECTED' && item.rejection_category !== 'quota_exhausted';
    }
    if (ledgerFilter === 'quota') {
      return item.verdict === 'REJECTED' && item.rejection_category === 'quota_exhausted';
    }
    return true;
  });

  $: graveyardEntries = reversedLedger.filter((item) => item.verdict === 'REJECTED');

  function toPolyline(points: CruciblePoint[] | undefined, width = 620, height = 200): string {
    if (!points || points.length === 0) return '';
    const padX = 28;
    const padY = 16;
    const innerW = width - padX * 2;
    const innerH = height - padY * 2;
    return points
      .map((pt) => {
        const x = padX + (pt.hour / 336) * innerW;
        const y = padY + (1 - Math.max(0, Math.min(1, pt.leontief_composite))) * innerH;
        return `${x.toFixed(1)},${y.toFixed(1)}`;
      })
      .join(' ');
  }

  function badgeClass(verdict: string, category: string): string {
    if (verdict === 'ACCEPTED' || verdict === 'PR_OPENED') return 'badge-accepted';
    if (verdict === 'REJECTED' && category === 'quota_exhausted') return 'badge-quota';
    if (verdict === 'REJECTED') return 'badge-rejected';
    return 'badge-neutral';
  }
</script>

<div class="horizon-shell">
  <!-- Epistemic Boundary Banner -->
  <aside class="epistemic-banner" role="note" aria-label="Epistemic Boundary Notice">
    <div class="banner-pill">
      CLASS: AUTONOMOUS_RECURSIVE_OUTPUT · LEDGER CHAIN: {status.ledger_chain_valid === false ? 'BROKEN' : 'VERIFIED'}
    </div>
    <p>
      <strong>Epistemic Boundary:</strong> Autonomous Horizon is a daily self-evolving simulation crucible and
      experimental research observatory. Every hypothesis, Red/Blue rollout, and synthetic audit here is
      <strong>strictly isolated</strong> from the human-audited 148-country HSRI benchmark and never modifies
      empirical national scores.
    </p>
  </aside>

  {#if status.stagnation_warning}
    <aside class="stagnation-banner" role="alert">
      <strong>Stagnation Warning:</strong> {status.rejection_streak ?? 0} consecutive rejections recorded without an
      accepted breakthrough. Review the Mutation Graveyard below for repeating failure modes.
    </aside>
  {/if}

  <!-- Hero Masthead -->
  <header class="horizon-header">
    <div class="eyebrow">HSRI FRONTIER OBSERVATORY · DAILY RECURSIVE EVOLUTION</div>
    <h1>Autonomous Horizon</h1>
    <p class="subtitle">
      Observe the system proposing hypotheses, running pure-Python adversarial decoupling crucibles, auditing its own
      equations, and recording both accepted breakthroughs and rejected mutations.
    </p>
  </header>

  <!-- Telemetry Strip -->
  <section class="telemetry-grid" aria-label="Autonomous Kernel Telemetry">
    <div class="stat-card">
      <span class="stat-label">Generation Cycles</span>
      <strong class="stat-value">{status.total_cycles}</strong>
      <span class="stat-sub">Mode: <code>{status.configured_mode}</code></span>
    </div>
    <div class="stat-card">
      <span class="stat-label">Accepted Builds</span>
      <strong class="stat-value accent">{status.accepted_count}</strong>
      <span class="stat-sub">Tier A verified outputs</span>
    </div>
    <div class="stat-card">
      <span class="stat-label">Mutation Graveyard</span>
      <strong class="stat-value warn">{status.rejected_verification_count + (status.rejected_skeptic_count ?? 0)}</strong>
      <span class="stat-sub">Verification &amp; Skeptic rejections</span>
    </div>
    <div class="stat-card">
      <span class="stat-label">Quota Aborts</span>
      <strong class="stat-value">{status.rejected_quota_count}</strong>
      <span class="stat-sub">Excluded from circuit breaker</span>
    </div>
    <div class="stat-card">
      <span class="stat-label">Self-Play League</span>
      <strong class="stat-value accent">
        {crucible?.cumulative_generations ?? 12} gen
      </strong>
      <span class="stat-sub">
        Hall-of-Fame league: {crucible?.league_size ?? 1} · Brier:{' '}
        {calibration?.mean_brier_score !== null && calibration?.mean_brier_score !== undefined
          ? calibration.mean_brier_score
          : 'calibrating'}
      </span>
    </div>
    <div class="stat-card">
      <span class="stat-label">Circuit Breaker</span>
      <strong class="stat-value {status.circuit_breaker_tripped ? 'warn' : 'accent'}">
        {status.consecutive_verification_failures} / {status.circuit_breaker_threshold}
      </strong>
      <span class="stat-sub">{status.circuit_breaker_tripped ? 'PAUSED FOR REVIEW' : 'Healthy ratchet'}</span>
    </div>
  </section>

  <!-- Humanity Readiness Guide (The World Guide) -->
  {#if playbook && playbook.directives.length > 0}
    <section class="panel" aria-label="Humanity Readiness Directives">
      <div class="panel-head">
        <h2>Humanity Readiness Guide (Live Self-Play Directives)</h2>
        <span class="badge badge-accepted">WORLD READINESS PLAYBOOK</span>
      </div>
      <p class="summary-line">
        Actionable resilience guidance distilled from cumulative Red/Blue self-play ({playbook.cumulative_self_play_generations} generations),
        Goodhart bottleneck audits, and live empirical telemetry.
      </p>
      <div class="directives-grid">
        {#each playbook.directives as dir}
          <article class="directive-card">
            <div class="directive-head">
              <code>{dir.directive_id} · {dir.domain}</code>
              <span class="badge {dir.priority === 'CRITICAL' ? 'badge-rejected' : 'badge-quota'}">{dir.priority}</span>
            </div>
            <h3>{dir.title}</h3>
            <p class="dir-evidence">{dir.discovered_evidence}</p>
            <div class="dir-actions">
              <p><strong>For Institutions:</strong> {dir.institutional_action}</p>
              <p><strong>For Citizens:</strong> {dir.citizen_action}</p>
            </div>
          </article>
        {/each}
      </div>
    </section>
  {/if}

  <!-- Latest Build Card -->
  <section class="panel" aria-label="Latest Autonomous Cycle">
    <div class="panel-head">
      <h2>Latest Autonomous Cycle</h2>
      {#if status.latest_cycle}
        <span class="badge {badgeClass(status.latest_cycle.verdict, status.latest_cycle.rejection_category)}">
          {status.latest_cycle.verdict}
        </span>
      {:else}
        <span class="badge badge-neutral">GENESIS STANDBY</span>
      {/if}
    </div>

    {#if status.latest_cycle}
      <div class="dispatch-meta">
        <span><strong>Cycle:</strong> <code>{status.latest_cycle.cycle_id}</code></span>
        <span><strong>Date:</strong> {status.latest_cycle.date}</span>
        <span><strong>Track:</strong> {status.latest_cycle.track}</span>
        {#if status.latest_cycle.quota_usage?.model}
          <span><strong>Model:</strong> <code>{status.latest_cycle.quota_usage.model}</code></span>
        {/if}
      </div>
      <p class="hypothesis-box">
        <strong>Hypothesis:</strong> {status.latest_cycle.hypothesis}
      </p>
      <p class="summary-line">{status.latest_cycle.mutation_summary}</p>
      {#if status.latest_cycle.failure_reason}
        <p class="failure-note"><strong>Failure Reason:</strong> {status.latest_cycle.failure_reason}</p>
      {/if}
    {:else}
      <p class="empty-state">
        The Autonomous Horizon kernel is armed in <code>{status.configured_mode}</code> mode and awaiting its first
        committed daily cycle. Once <code>HSRI_AUTONOMOUS_MODE</code> is active, each daily cron run appends verified
        dispatches, Red/Blue crucible trajectories, and rejected mutations here.
      </p>
    {/if}

    {#if dispatches.length > 0}
      <div class="dispatch-archive">
        <h3>Recent Frontier Dispatches</h3>
        {#each dispatches.slice(0, 3) as disp}
          <details class="dispatch-item">
            <summary><code>{disp.date}</code> — {disp.fileName}</summary>
            <pre class="dispatch-pre">{disp.excerpt}</pre>
          </details>
        {/each}
      </div>
    {/if}
  </section>

  <!-- Interactive Crucible Trajectory Viewer -->
  <section class="panel" aria-label="Crucible Trajectory Viewer">
    <div class="panel-head">
      <h2>Pure-Python Crucible Trajectory</h2>
      <span class="badge badge-neutral">0 LLM CALLS · SELF-PLAY</span>
    </div>

    {#if crucible}
      <p class="summary-line">
        <strong>Target Archetype:</strong> {crucible.archetype_name} ·
        Baseline T<sub>half</sub>: <strong>{crucible.metrics.baseline_t_half_hours}h</strong> →
        Red Attack: <strong class="text-warn">{crucible.metrics.red_attack_t_half_hours}h</strong>
        (compression {crucible.metrics.cascade_compression_hours}h) →
        Blue Defended: <strong class="text-accent">{crucible.metrics.blue_defended_t_half_hours}h</strong>
        (recovery +{crucible.metrics.defense_recovery_hours}h)
      </p>

      <div class="svg-wrap">
        <svg viewBox="0 0 620 210" class="crucible-svg" role="img" aria-label="Red vs Blue 336-hour resilience trajectory">
          <line x1="28" y1="16" x2="28" y2="184" stroke="currentColor" stroke-opacity="0.2" />
          <line x1="28" y1="184" x2="592" y2="184" stroke="currentColor" stroke-opacity="0.2" />
          <line x1="28" y1="100" x2="592" y2="100" stroke="currentColor" stroke-opacity="0.15" stroke-dasharray="4 4" />

          <polyline
            fill="none"
            stroke="#64748b"
            stroke-width="2"
            stroke-dasharray="5 4"
            points={toPolyline(crucible.trajectories.baseline)}
          />
          <polyline
            fill="none"
            stroke="#dc2626"
            stroke-width="2.5"
            points={toPolyline(crucible.trajectories.red_attack)}
          />
          <polyline
            fill="none"
            stroke="#1b6756"
            stroke-width="2.5"
            points={toPolyline(crucible.trajectories.blue_defended)}
          />

          <text x="32" y="28" font-size="10" fill="currentColor" opacity="0.65">1.0 Leontief</text>
          <text x="32" y="96" font-size="10" fill="currentColor" opacity="0.65">0.50 T_half</text>
          <text x="545" y="198" font-size="10" fill="currentColor" opacity="0.65">336h (14d)</text>
        </svg>
        <div class="legend">
          <span><i class="dot dot-base"></i> Baseline</span>
          <span><i class="dot dot-red"></i> Co-Evolved Red Shock</span>
          <span><i class="dot dot-blue"></i> Co-Evolved Blue Defense</span>
        </div>
      </div>

      <div class="policy-split">
        {#if crucible.discovered_red_policy}
          <div class="policy-box">
            <h3>Discovered Red Shock Sequence</h3>
            <ul>
              {#each crucible.discovered_red_policy.shocks as s}
                <li>Hour <code>{s.hour}h</code>: <strong>{s.subsystem}</strong> (severity <code>{s.severity}</code>)</li>
              {/each}
            </ul>
          </div>
        {/if}
        {#if crucible.discovered_blue_policy}
          <div class="policy-box">
            <h3>Co-Evolved Blue Air-Gap Policy</h3>
            <p>Trigger Air-Gap at Hour <code>{crucible.discovered_blue_policy.airgap_hour}h</code></p>
            <ul>
              {#each Object.entries(crucible.discovered_blue_policy.buffer_bonus_hours) as [sub, hrs]}
                <li>{sub}: <code>+{hrs}h</code> buffer</li>
              {/each}
            </ul>
          </div>
        {/if}
      </div>
    {:else}
      <p class="empty-state">
        No live crucible rollout committed yet. Once the first active daily run executes, 336-hour Red vs. Blue
        trajectories render here automatically.
      </p>
    {/if}
  </section>

  <!-- Tipping Point & Goodhart Audit -->
  {#if tipping || audit}
    <section class="two-col">
      {#if tipping}
        <div class="panel">
          <h2>Air-Gap Tipping Cliff</h2>
          <p class="summary-line">
            Critical cliff discovered at <strong>{tipping.cliff_airgap_hour}h</strong>
            (best T<sub>half</sub> <code>{tipping.best_t_half_hours}h</code> vs. worst <code>{tipping.worst_t_half_hours}h</code>).
          </p>
          <table class="mini-table">
            <thead>
              <tr><th>Air-Gap</th><th>T_half</th><th>Day 14</th></tr>
            </thead>
            <tbody>
              {#each tipping.sweep as pt}
                <tr>
                  <td>{pt.airgap_hour}h</td>
                  <td>{pt.t_half_crossing_hours}h</td>
                  <td>{pt.day_14_residual}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
      {/if}

      {#if audit}
        <div class="panel">
          <h2>Goodhart Boundary Audit</h2>
          <p class="summary-line">{audit.headline_finding}</p>
          <table class="mini-table">
            <thead>
              <tr><th>ISO</th><th>Bottleneck</th><th>Goodhart Gap</th><th>Leverage</th></tr>
            </thead>
            <tbody>
              {#each audit.countries as row}
                <tr>
                  <td><strong>{row.iso}</strong></td>
                  <td><code>{row.bottleneck_pillar}</code></td>
                  <td>{row.goodhart_divergence}</td>
                  <td>{row.bottleneck_leverage_ratio}×</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
      {/if}
    </section>
  {/if}

  {#if crucibleV2 || onlineCalibration}
    <section class="two-col" aria-label="Crucible v2 Capability and Online Hedge Calibration">
      {#if crucibleV2}
        <div class="panel">
          <div class="panel-head">
            <h2>Crucible v2: Held-Out Exploitability</h2>
            <span class="badge {crucibleV2.beats_all_heuristics_on_exploitability ? 'badge-accepted' : 'badge-quota'}">
              {crucibleV2.beats_all_heuristics_on_exploitability ? 'BEATS HEURISTICS' : 'TRAINING'}
            </span>
          </div>
          <p class="summary-line">
            Closed-loop reactive Blue ES vs MCTS best-response Red across dual physics (<code>dyn_a</code> threshold vs
            <code>dyn_b</code> stock-flow) with shared <code>common_cause</code> automation hub.
          </p>
          <table class="mini-table">
            <tbody>
              <tr><td>Held-Out Exploitability (Lower = Safer)</td><td><strong>{crucibleV2.held_out_exploitability}</strong></td></tr>
              <tr><td>Best Heuristic (<code>{crucibleV2.best_heuristic_name}</code>)</td><td>{crucibleV2.best_heuristic_exploitability}</td></tr>
              <tr><td>Exploitability Reduction</td><td><strong>{crucibleV2.exploitability_reduction_vs_heuristic >= 0 ? '+' : ''}{crucibleV2.exploitability_reduction_vs_heuristic}</strong></td></tr>
              <tr><td>Dual Physics AUC (<code>dyn_a</code> / <code>dyn_b</code>)</td><td>{crucibleV2.dyn_a_vs_dyn_b.dyn_a_auc} / {crucibleV2.dyn_a_vs_dyn_b.dyn_b_auc}</td></tr>
              <tr><td>Common-Cause Hub Min Health</td><td>{crucibleV2.common_cause_min_health}</td></tr>
              <tr><td>Nash Value / MAP-Elites QD Cells</td><td>{crucibleV2.nash_league.nash_game_value_auc} / {crucibleV2.qd_archive_summary.archive_cells_filled} cells (L{crucibleV2.qd_archive_summary.complexity_level})</td></tr>
            </tbody>
          </table>
        </div>
      {/if}

      {#if onlineCalibration}
        <div class="panel">
          <div class="panel-head">
            <h2>Online Hedge Forecaster (Brier Skill)</h2>
            <span class="badge badge-neutral">0 LLM CALLS</span>
          </div>
          <p class="summary-line"><strong>Skill Verdict:</strong> <code>{onlineCalibration.skill_verdict}</code></p>
          <table class="mini-table">
            <tbody>
              <tr><td>Resolved Forecast Windows</td><td>{onlineCalibration.resolved_windows}</td></tr>
              <tr><td>BSS vs Climatology / Persistence</td><td>{onlineCalibration.bss_vs_climatology ?? 'N/A'} / {onlineCalibration.bss_vs_persistence ?? 'N/A'}</td></tr>
              {#each Object.entries(onlineCalibration.expert_weights) as [expName, w]}
                <tr><td>Expert Weight: <code>{expName}</code></td><td>{(w * 100).toFixed(1)}%</td></tr>
              {/each}
            </tbody>
          </table>
        </div>
      {/if}
    </section>
  {/if}

  {#if baselineBenchmark}
    <section class="panel" aria-label="Baseline Bank Held-Out Comparison">
      <div class="panel-head">
        <h2>Held-Out Baseline Bank ({baselineBenchmark.held_out_suite_size} Unseen Shock Suites)</h2>
        <span class="badge {baselineBenchmark.beats_all_baselines ? 'badge-accepted' : 'badge-quota'}">
          Margin vs {baselineBenchmark.best_baseline_name}: {baselineBenchmark.margin_over_best_baseline_auc >= 0 ? '+' : ''}{baselineBenchmark.margin_over_best_baseline_auc} AUC
        </span>
      </div>
      <table class="mini-table">
        <thead>
          <tr><th>Policy</th><th>Mean AUC</th><th>Mean T<sub>half</sub></th><th>Worst T<sub>half</sub></th></tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Evolved Blue Champion</strong></td>
            <td><strong>{baselineBenchmark.evolved_blue.mean_auc_health}</strong></td>
            <td>{baselineBenchmark.evolved_blue.mean_t_half_hours}h</td>
            <td>{baselineBenchmark.evolved_blue.worst_t_half_hours}h</td>
          </tr>
          {#each Object.entries(baselineBenchmark.baselines) as [name, b]}
            <tr>
              <td><code>{name}</code></td>
              <td>{b.mean_auc_health}</td>
              <td>{b.mean_t_half_hours}h</td>
              <td>{b.worst_t_half_hours}h</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </section>
  {/if}

  <!-- Mutation Graveyard & Full Ledger -->
  <section class="panel" aria-label="Mutation Graveyard and Chronicle">
    <div class="panel-head">
      <h2>Mutation Graveyard &amp; Evolution Chronicle</h2>
      <div class="filter-tabs" role="tablist">
        <button class:active={ledgerFilter === 'all'} on:click={() => (ledgerFilter = 'all')}>All ({ledger.length})</button>
        <button class:active={ledgerFilter === 'accepted'} on:click={() => (ledgerFilter = 'accepted')}>Accepted</button>
        <button class:active={ledgerFilter === 'rejected'} on:click={() => (ledgerFilter = 'rejected')}>
          Graveyard ({graveyardEntries.length})
        </button>
        <button class:active={ledgerFilter === 'quota'} on:click={() => (ledgerFilter = 'quota')}>Quota Aborts</button>
      </div>
    </div>

    {#if filteredLedger.length > 0}
      <div class="ledger-list">
        {#each filteredLedger as entry}
          <article class="ledger-row">
            <div class="ledger-top">
              <code>{entry.cycle_id}</code>
              <span>{entry.date}</span>
              <span>{entry.track}</span>
              <span class="badge {badgeClass(entry.verdict, entry.rejection_category)}">
                {entry.verdict}{#if entry.rejection_category !== 'none'}: {entry.rejection_category}{/if}
              </span>
            </div>
            <p class="ledger-hyp">{entry.hypothesis}</p>
            <p class="ledger-sum">{entry.mutation_summary}</p>
            {#if entry.failure_reason}
              <p class="failure-note">{entry.failure_reason}</p>
            {/if}
          </article>
        {/each}
      </div>
    {:else}
      <p class="empty-state">No entries match the selected filter yet.</p>
    {/if}
  </section>

  {#if findings && findings.finding_cards.length > 0}
    <section class="panel" aria-label="S0 to S3 Epistemic Stage Gates and Decoupling Drills">
      <div class="panel-head">
        <h2>S0–S3 Finding Cards &amp; Common-Cause Decoupling Drills</h2>
        <span class="badge {findings.s2_empirical_gate_open ? 'badge-accepted' : 'badge-quota'}">
          GATE: {findings.highest_verified_stage} {findings.s2_empirical_gate_open ? '(EMPIRICAL S2 OPEN)' : '(S2 SAMPLE-GATED)'}
        </span>
      </div>
      <p class="summary-line">
        Epistemic ladder enforcing Rule 12 separation: synthetic simulation claims (<code>S0–S1</code>) cannot promote
        into real-world guidance (<code>S2–S3</code>) until non-overlapping empirical windows clear Brier skill bounds and
        human decoupling drills are executed.
      </p>
      <div class="directives-grid">
        {#each findings.finding_cards as card}
          <article class="directive-card">
            <div class="directive-head">
              <code>{card.stage} · {card.stage_name}</code>
              <span class="badge {card.status === 'VERIFIED' ? 'badge-accepted' : card.status.includes('GATED') ? 'badge-quota' : 'badge-neutral'}">
                {card.status}
              </span>
            </div>
            <h3>{card.title}</h3>
            <p class="dir-evidence">{card.claim}</p>
            <div class="dir-actions">
              <p><strong>Falsification:</strong> {card.falsification_criteria}</p>
            </div>
          </article>
        {/each}
      </div>

      {#if findings.decoupling_drills.length > 0}
        <h3 style="margin-top: 1.25rem;">Executable Decoupling Drills (Common-Cause Hub Quarantine)</h3>
        <div class="directives-grid">
          {#each findings.decoupling_drills as drill}
            <article class="directive-card">
              <div class="directive-head">
                <code>{drill.drill_id} · {drill.inject_ref}</code>
                <span class="badge badge-neutral">{drill.trigger_window}</span>
              </div>
              <h3>{drill.target_subsystem}</h3>
              <p class="dir-evidence"><strong>Signal:</strong> <code>{drill.severity_signal}</code></p>
              <ul class="proposal-list">
                {#each drill.operator_steps as step}
                  <li>{step}</li>
                {/each}
              </ul>
              <div class="dir-actions">
                <p><strong>Pass Check:</strong> {drill.verification_check}</p>
              </div>
            </article>
          {/each}
        </div>
      {/if}
    </section>
  {/if}

  <!-- Tier B Pending Proposals -->
  {#if proposals.length > 0}
    <section class="panel" aria-label="Tier B Code Proposals">
      <h2>Tier B Code &amp; Spec-then-Compile Plugin Proposals (Maintainer Review Required)</h2>
      <ul class="proposal-list">
        {#each proposals as p}
          <li>
            <code>{p.proposal_id}</code> ({p.date}{#if p.kind} · <code>{p.kind}</code>{/if}) · Branch <code>{p.branch_name}</code> —
            {p.summary} [Verified: <strong>{p.verification_passed ? 'YES' : 'NO'}</strong>]
          </li>
        {/each}
      </ul>
    </section>
  {/if}
</div>

<style>
  .horizon-shell {
    padding: 2rem 0 4rem;
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
  }

  .epistemic-banner {
    background: var(--bg-surface-elevated, var(--bg-surface));
    border: 1px solid var(--accent-primary, #1b6756);
    border-left: 5px solid var(--accent-primary, #1b6756);
    border-radius: 10px;
    padding: 1rem 1.25rem;
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
  }

  .banner-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: var(--accent-primary, #1b6756);
  }

  .epistemic-banner p {
    margin: 0;
    font-size: 0.92rem;
    line-height: 1.55;
    color: var(--text-secondary);
  }

  .stagnation-banner {
    background: rgba(185, 28, 28, 0.08);
    border: 1px solid rgba(185, 28, 28, 0.35);
    border-left: 5px solid #b91c1c;
    border-radius: 10px;
    padding: 0.85rem 1.15rem;
    font-size: 0.9rem;
    color: var(--text-primary);
  }

  .horizon-header h1 {
    margin: 0.3rem 0 0.5rem;
    font-size: clamp(2rem, 4vw, 2.9rem);
    line-height: 1.1;
  }

  .eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
    letter-spacing: 0.08em;
    color: var(--accent-primary, #1b6756);
    font-weight: 600;
  }

  .subtitle {
    margin: 0;
    max-width: 68ch;
    color: var(--text-secondary);
    line-height: 1.6;
  }

  .telemetry-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 0.9rem;
  }

  .stat-card,
  .panel {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 1.15rem 1.25rem;
  }

  .stat-card {
    display: flex;
    flex-direction: column;
    gap: 0.3rem;
  }

  .stat-label {
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--text-secondary);
  }

  .stat-value {
    font-size: 1.7rem;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
  }

  .stat-value.accent,
  .text-accent {
    color: var(--accent-primary, #1b6756);
  }

  .stat-value.warn,
  .text-warn {
    color: #b91c1c;
  }

  .stat-sub {
    font-size: 0.8rem;
    color: var(--text-secondary);
  }

  .panel-head {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.9rem;
  }

  .panel-head h2,
  .panel h2 {
    margin: 0;
    font-size: 1.2rem;
  }

  .badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.25rem 0.6rem;
    border-radius: 999px;
    border: 1px solid var(--border-subtle);
  }

  .badge-accepted {
    background: rgba(27, 103, 86, 0.12);
    color: #1b6756;
    border-color: rgba(27, 103, 86, 0.35);
  }

  .badge-rejected {
    background: rgba(185, 28, 28, 0.12);
    color: #b91c1c;
    border-color: rgba(185, 28, 28, 0.35);
  }

  .badge-quota {
    background: rgba(217, 119, 6, 0.12);
    color: #b45309;
    border-color: rgba(217, 119, 6, 0.35);
  }

  .badge-neutral {
    background: var(--bg-canvas);
    color: var(--text-secondary);
  }

  .dispatch-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 1rem;
    font-size: 0.86rem;
    color: var(--text-secondary);
    margin-bottom: 0.75rem;
  }

  .hypothesis-box {
    background: var(--bg-canvas);
    border-left: 3px solid var(--accent-primary, #1b6756);
    padding: 0.75rem 1rem;
    border-radius: 6px;
    margin: 0 0 0.6rem;
  }

  .summary-line {
    margin: 0 0 0.8rem;
    color: var(--text-secondary);
    line-height: 1.55;
  }

  .empty-state {
    margin: 0;
    color: var(--text-secondary);
    line-height: 1.6;
  }

  .failure-note {
    margin: 0.4rem 0 0;
    color: #b91c1c;
    font-size: 0.86rem;
  }

  .svg-wrap {
    margin: 1rem 0;
    background: var(--bg-canvas);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.75rem;
  }

  .crucible-svg {
    width: 100%;
    height: auto;
    display: block;
  }

  .legend {
    display: flex;
    flex-wrap: wrap;
    gap: 1.25rem;
    font-size: 0.82rem;
    margin-top: 0.5rem;
    color: var(--text-secondary);
  }

  .dot {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    margin-right: 0.35rem;
  }
  .dot-base { background: #64748b; }
  .dot-red { background: #dc2626; }
  .dot-blue { background: #1b6756; }

  .policy-split,
  .two-col {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 1rem;
  }

  .policy-box {
    background: var(--bg-canvas);
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 0.9rem 1rem;
  }

  .policy-box h3 {
    margin: 0 0 0.5rem;
    font-size: 0.96rem;
  }

  .policy-box ul {
    margin: 0;
    padding-left: 1.2rem;
    font-size: 0.88rem;
  }

  .mini-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.86rem;
  }

  .mini-table th,
  .mini-table td {
    text-align: left;
    padding: 0.45rem 0.5rem;
    border-bottom: 1px solid var(--border-subtle);
  }

  .filter-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
  }

  .filter-tabs button {
    background: var(--bg-canvas);
    border: 1px solid var(--border-subtle);
    color: var(--text-secondary);
    padding: 0.3rem 0.7rem;
    border-radius: 999px;
    font-size: 0.8rem;
    cursor: pointer;
  }

  .filter-tabs button.active {
    background: var(--accent-primary, #1b6756);
    color: #fff;
    border-color: transparent;
  }

  .ledger-list {
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
  }

  .ledger-row {
    background: var(--bg-canvas);
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 0.85rem 1rem;
  }

  .ledger-top {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.75rem;
    font-size: 0.82rem;
    margin-bottom: 0.4rem;
  }

  .ledger-hyp {
    margin: 0 0 0.25rem;
    font-weight: 600;
    font-size: 0.94rem;
  }

  .ledger-sum {
    margin: 0;
    font-size: 0.86rem;
    color: var(--text-secondary);
  }

  .dispatch-archive {
    margin-top: 1rem;
  }

  .dispatch-archive h3 {
    font-size: 1rem;
    margin: 0 0 0.5rem;
  }

  .dispatch-item {
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 0.5rem 0.75rem;
    margin-bottom: 0.5rem;
    background: var(--bg-canvas);
  }

  .dispatch-pre {
    white-space: pre-wrap;
    font-size: 0.8rem;
    margin: 0.6rem 0 0;
    color: var(--text-secondary);
  }

  .proposal-list {
    margin: 0.5rem 0 0;
    padding-left: 1.25rem;
    font-size: 0.88rem;
  }

  .directives-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
    gap: 1rem;
  }

  .directive-card {
    background: var(--bg-canvas);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 1rem;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .directive-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.78rem;
  }

  .directive-card h3 {
    margin: 0;
    font-size: 1rem;
    line-height: 1.35;
  }

  .dir-evidence {
    margin: 0;
    font-size: 0.84rem;
    color: var(--text-secondary);
    line-height: 1.5;
  }

  .dir-actions {
    border-top: 1px solid var(--border-subtle);
    padding-top: 0.5rem;
    font-size: 0.84rem;
    line-height: 1.45;
  }

  .dir-actions p {
    margin: 0.25rem 0;
  }
</style>
