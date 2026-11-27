import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  FileText, Play, Download, ChevronDown, ChevronRight, AlertTriangle,
  CheckCircle, TrendingUp, Clock, RefreshCw, Info, Shield, GitMerge, FileDown
} from 'lucide-react';
import toast from 'react-hot-toast';
import { getProjects, getDigests, generateDigest, getDigestDownloadUrl } from '../services/api';
import { Card, StatusBadge, SeverityBadge, LoadingSpinner, EmptyState } from '../components/UI';

function DigestSection({ title, icon: Icon, iconColor = 'text-blue-400', children, defaultOpen = true }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="border border-slate-700 rounded-lg overflow-hidden">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between p-4 bg-slate-800 hover:bg-slate-700/60 transition-colors"
      >
        <div className="flex items-center gap-2">
          {Icon && <Icon size={15} className={iconColor} />}
          <span className="text-white font-medium text-sm">{title}</span>
        </div>
        {open ? <ChevronDown size={14} className="text-slate-400" /> : <ChevronRight size={14} className="text-slate-400" />}
      </button>
      {open && <div className="p-4 bg-slate-900/30">{children}</div>}
    </div>
  );
}

function DigestViewer({ digest }) {
  const content = digest.digest_content || {};
  const overall = content.overall_project_status || {};
  const statusColor = {
    'On Track': 'text-green-400',
    'At Risk': 'text-amber-400',
    'Delayed': 'text-amber-400',
    'Critical': 'text-red-400',
  }[overall.status] || 'text-slate-300';

  return (
    <div className="space-y-3">
      {/* Overall Status Banner */}
      {overall.status && (
        <div className="p-4 bg-slate-800 border border-slate-700 rounded-xl flex items-center justify-between flex-wrap gap-3">
          <div>
            <div className="text-xs text-slate-400 mb-1">Overall Project Status</div>
            <div className={`text-xl font-bold ${statusColor}`}>{overall.status}</div>
          </div>
          {overall.current_completion_percentage != null && (
            <div className="text-right">
              <div className="text-xs text-slate-400 mb-1">Completion</div>
              <div className="text-xl font-bold text-white">{overall.current_completion_percentage}%</div>
              {overall.previous_completion_percentage != null && (
                <div className="text-xs text-green-400">
                  ↑ from {overall.previous_completion_percentage}%
                </div>
              )}
            </div>
          )}
          {overall.key_concern && (
            <div className="flex-1 min-w-0">
              <div className="text-xs text-slate-400 mb-1">Key Concern</div>
              <div className="text-amber-300 text-sm">{overall.key_concern}</div>
            </div>
          )}
        </div>
      )}

      {/* Executive Summary */}
      {content.executive_summary && (
        <DigestSection title="Executive Summary" icon={FileText}>
          <p className="text-slate-300 text-sm leading-relaxed">{content.executive_summary}</p>
        </DigestSection>
      )}

      {/* Key Developments */}
      {(content.key_developments || []).length > 0 && (
        <DigestSection title="Key Developments" icon={TrendingUp} iconColor="text-blue-400">
          <div className="space-y-3">
            {content.key_developments.map((dev, i) => (
              <div key={i} className="border-l-2 border-blue-600 pl-3">
                <div className="text-white text-sm font-medium">{dev.title}</div>
                <div className="text-slate-400 text-sm mt-0.5">{dev.description}</div>
                {dev.source && <div className="text-slate-500 text-xs mt-1">📄 {dev.source}</div>}
              </div>
            ))}
          </div>
        </DigestSection>
      )}

      {/* Progress & Milestones */}
      {(content.progress_and_milestones || []).length > 0 && (
        <DigestSection title="Progress & Milestones" icon={CheckCircle} iconColor="text-green-400">
          <div className="space-y-2">
            {content.progress_and_milestones.map((ms, i) => {
              const statusClr = {
                completed: 'text-green-400', in_progress: 'text-blue-400',
                delayed: 'text-amber-400', pending: 'text-slate-400',
              }[ms.status] || 'text-slate-300';
              return (
                <div key={i} className="flex items-start gap-3 p-2 bg-slate-800/50 rounded">
                  <span className={`text-xs font-medium mt-0.5 ${statusClr}`}>{ms.status?.replace('_', ' ').toUpperCase()}</span>
                  <div>
                    <div className="text-white text-sm">{ms.milestone}</div>
                    <div className="text-slate-400 text-xs">{ms.detail}</div>
                    {ms.source && <div className="text-slate-500 text-xs mt-0.5">📄 {ms.source}</div>}
                  </div>
                </div>
              );
            })}
          </div>
        </DigestSection>
      )}

      {/* Budget & Schedule */}
      {content.budget_and_schedule && (
        <DigestSection title="Budget & Schedule" icon={Clock} iconColor="text-purple-400">
          <div className="grid grid-cols-2 gap-4 mb-3">
            <div>
              <div className="text-xs text-slate-400">Budget Status</div>
              <div className="text-white font-medium">{content.budget_and_schedule.budget_status || 'N/A'}</div>
            </div>
            <div>
              <div className="text-xs text-slate-400">Schedule Status</div>
              <div className="text-white font-medium">{content.budget_and_schedule.schedule_status || 'N/A'}</div>
            </div>
          </div>
          {(content.budget_and_schedule.details || []).map((d, i) => (
            <div key={i} className="text-slate-300 text-sm mb-1">• {d}</div>
          ))}
        </DigestSection>
      )}

      {/* New & Escalating Risks */}
      {(content.new_and_escalating_risks || []).length > 0 && (
        <DigestSection title="New & Escalating Risks" icon={AlertTriangle} iconColor="text-red-400" defaultOpen={true}>
          <div className="space-y-3">
            {content.new_and_escalating_risks.map((risk, i) => (
              <div key={i} className="p-3 bg-red-900/20 border border-red-800/40 rounded-lg">
                <div className="flex items-center gap-2 mb-1">
                  <SeverityBadge severity={risk.severity} />
                  <span className="text-xs text-slate-400 uppercase">{risk.status}</span>
                </div>
                <div className="text-white text-sm">{risk.risk}</div>
                {risk.impact && <div className="text-slate-400 text-xs mt-1">Impact: {risk.impact}</div>}
                {risk.source && <div className="text-slate-500 text-xs mt-1">📄 {risk.source}</div>}
              </div>
            ))}
          </div>
        </DigestSection>
      )}

      {/* Unresolved Issues */}
      {(content.unresolved_issues || []).length > 0 && (
        <DigestSection title="Unresolved Issues" icon={Clock} iconColor="text-amber-400">
          <div className="space-y-2">
            {content.unresolved_issues.map((issue, i) => (
              <div key={i} className="p-3 bg-amber-900/20 border border-amber-800/40 rounded-lg">
                <div className="text-white text-sm">{issue.issue}</div>
                {issue.weeks_unresolved && (
                  <div className="text-amber-400 text-xs mt-1">{issue.weeks_unresolved} week(s) unresolved</div>
                )}
                {issue.source && <div className="text-slate-500 text-xs mt-1">📄 {issue.source}</div>}
              </div>
            ))}
          </div>
        </DigestSection>
      )}

      {/* Cross-Document Inconsistencies */}
      {(content.cross_document_inconsistencies || []).length > 0 && (
        <DigestSection title="Cross-Document Inconsistencies" icon={GitMerge} iconColor="text-orange-400">
          <div className="space-y-3">
            {content.cross_document_inconsistencies.map((inc, i) => (
              <div key={i} className="p-3 bg-orange-900/20 border border-orange-800/40 rounded-lg">
                <div className="text-orange-300 text-sm font-medium">{inc.topic}</div>
                <div className="text-slate-300 text-sm mt-1">{inc.finding}</div>
                {(inc.sources || []).length > 0 && (
                  <div className="text-slate-500 text-xs mt-1">Sources: {inc.sources.join(' | ')}</div>
                )}
              </div>
            ))}
          </div>
        </DigestSection>
      )}

      {/* Decisions Required */}
      {(content.decisions_required || []).length > 0 && (
        <DigestSection title="Decisions Required" icon={Shield} iconColor="text-blue-400" defaultOpen={true}>
          <div className="space-y-3">
            {content.decisions_required.map((dec, i) => {
              const urgencyColor = { immediate: 'text-red-400', this_week: 'text-amber-400', this_month: 'text-blue-400' }[dec.urgency] || 'text-slate-300';
              return (
                <div key={i} className="p-3 bg-blue-900/20 border border-blue-800/40 rounded-lg">
                  <div className="flex items-center gap-2 mb-1">
                    <span className={`text-xs font-bold uppercase ${urgencyColor}`}>{dec.urgency?.replace('_', ' ')}</span>
                  </div>
                  <div className="text-white text-sm font-medium">{dec.decision}</div>
                  {dec.context && <div className="text-slate-400 text-xs mt-1">{dec.context}</div>}
                </div>
              );
            })}
          </div>
        </DigestSection>
      )}

      {/* Recommended Actions */}
      {(content.recommended_actions || []).length > 0 && (
        <DigestSection title="Recommended Actions" icon={CheckCircle} iconColor="text-green-400">
          <div className="space-y-2">
            {content.recommended_actions.map((action, i) => (
              <div key={i} className="flex items-start gap-2">
                <span className="text-green-400 mt-0.5 flex-shrink-0">•</span>
                <div>
                  <span className="text-white text-sm">{action.action}</span>
                  <span className="text-slate-400 text-xs ml-2">
                    {action.responsible ? `— ${action.responsible}` : ''} {action.timeline ? `| ${action.timeline}` : ''}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </DigestSection>
      )}

      {/* Sources */}
      {(content.supporting_sources || []).length > 0 && (
        <DigestSection title="Supporting Sources" icon={FileText} iconColor="text-slate-400" defaultOpen={false}>
          <div className="space-y-2">
            {content.supporting_sources.map((src, i) => (
              <div key={i} className="text-sm">
                <span className="text-blue-400">📄 {src.filename}</span>
                {src.type && <span className="text-slate-500 text-xs ml-2">({src.type})</span>}
                {src.reporting_period && <span className="text-slate-500 text-xs ml-2">{src.reporting_period}</span>}
                {src.key_contributions && <div className="text-slate-400 text-xs ml-5">{src.key_contributions}</div>}
              </div>
            ))}
          </div>
        </DigestSection>
      )}

      {content.data_limitations && (
        <div className="p-3 bg-slate-800/50 border border-slate-700 rounded-lg flex items-start gap-2">
          <Info size={14} className="text-slate-400 mt-0.5 flex-shrink-0" />
          <p className="text-slate-400 text-xs">{content.data_limitations}</p>
        </div>
      )}
    </div>
  );
}

export default function Digests() {
  const [searchParams] = useSearchParams();
  const [projects, setProjects] = useState([]);
  const [selectedProject, setSelectedProject] = useState(searchParams.get('project') || '');
  const [digests, setDigests] = useState([]);
  const [selectedDigest, setSelectedDigest] = useState(null);
  const [generating, setGenerating] = useState(false);
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    week_start: '',
    week_end: '',
    reporting_week: '',
    force_regenerate: false,
  });

  useEffect(() => {
    getProjects().then(r => {
      setProjects(r.data);
      if (!selectedProject && r.data.length > 0) setSelectedProject(String(r.data[0].id));
    });
  }, []);

  const loadDigests = async () => {
    if (!selectedProject) return;
    setLoading(true);
    try {
      const res = await getDigests(selectedProject);
      const sorted = (res.data || []).sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
      setDigests(sorted);
      if (sorted.length > 0 && !selectedDigest) setSelectedDigest(sorted[0]);
    } catch {
      toast.error('Failed to load digests');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedProject) {
      setSelectedDigest(null);
      loadDigests();
    }
  }, [selectedProject]);

  const handleGenerate = async () => {
    if (!form.week_start || !form.week_end) {
      toast.error('Please set the reporting period (start and end dates)');
      return;
    }
    setGenerating(true);
    try {
      const res = await generateDigest(selectedProject, {
        week_start: form.week_start,
        week_end: form.week_end,
        reporting_week: form.reporting_week || undefined,
        force_regenerate: form.force_regenerate,
      });
      toast.success('Digest generated successfully!');
      await loadDigests();
      setSelectedDigest(res.data);
    } catch (err) {
      const msg = err.response?.data?.detail || 'Generation failed';
      toast.error(msg);
    } finally {
      setGenerating(false);
    }
  };

  const handleDownload = (digestId) => {
    const url = getDigestDownloadUrl(digestId);
    window.open(url, '_blank');
  };

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Weekly Digests</h1>
        <p className="text-slate-400 text-sm mt-1">Generate and review automated executive intelligence reports</p>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-4 gap-6">
        {/* Left Panel: Controls + History */}
        <div className="xl:col-span-1 space-y-4">
          {/* Project Selector */}
          <Card>
            <label className="block text-xs text-slate-400 mb-1.5">Project</label>
            <select
              value={selectedProject}
              onChange={e => setSelectedProject(e.target.value)}
              className="w-full bg-slate-900 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm focus:border-blue-500 focus:outline-none"
            >
              {projects.map(p => <option key={p.id} value={String(p.id)}>{p.name}</option>)}
            </select>
          </Card>

          {/* Generate Digest */}
          <Card>
            <h3 className="text-white font-medium text-sm mb-3 flex items-center gap-2">
              <Play size={14} className="text-blue-400" />
              Generate Digest
            </h3>
            <div className="space-y-3">
              <div>
                <label className="block text-xs text-slate-400 mb-1">Week Start</label>
                <input type="date" value={form.week_start}
                  onChange={e => setForm({ ...form, week_start: e.target.value })}
                  className="w-full bg-slate-900 border border-slate-600 rounded-lg px-2 py-1.5 text-white text-xs focus:border-blue-500 focus:outline-none" />
              </div>
              <div>
                <label className="block text-xs text-slate-400 mb-1">Week End</label>
                <input type="date" value={form.week_end}
                  onChange={e => setForm({ ...form, week_end: e.target.value })}
                  className="w-full bg-slate-900 border border-slate-600 rounded-lg px-2 py-1.5 text-white text-xs focus:border-blue-500 focus:outline-none" />
              </div>
              <div>
                <label className="block text-xs text-slate-400 mb-1">Reporting Week (optional)</label>
                <input type="text" placeholder="2026-W47" value={form.reporting_week}
                  onChange={e => setForm({ ...form, reporting_week: e.target.value })}
                  className="w-full bg-slate-900 border border-slate-600 rounded-lg px-2 py-1.5 text-white text-xs focus:border-blue-500 focus:outline-none" />
              </div>
              <label className="flex items-center gap-2 cursor-pointer">
                <input type="checkbox" checked={form.force_regenerate}
                  onChange={e => setForm({ ...form, force_regenerate: e.target.checked })}
                  className="rounded" />
                <span className="text-xs text-slate-400">Force regenerate</span>
              </label>
              <button
                onClick={handleGenerate}
                disabled={generating || !selectedProject}
                className="w-full flex items-center justify-center gap-2 py-2.5 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white rounded-lg text-sm font-medium transition-colors"
              >
                {generating ? (
                  <><div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" /> Generating...</>
                ) : (
                  <><Play size={14} /> Generate Digest</>
                )}
              </button>
              {generating && (
                <p className="text-xs text-slate-400 text-center">Running 5-agent workflow... this may take 1–2 minutes</p>
              )}
            </div>
          </Card>

          {/* History */}
          <Card>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-white font-medium text-sm">History</h3>
              <button onClick={loadDigests} className="text-slate-400 hover:text-white transition-colors">
                <RefreshCw size={12} />
              </button>
            </div>
            {loading ? (
              <div className="flex justify-center py-4"><LoadingSpinner size="sm" /></div>
            ) : digests.length === 0 ? (
              <p className="text-slate-400 text-xs text-center py-4">No digests yet</p>
            ) : (
              <div className="space-y-2">
                {digests.map(d => (
                  <button
                    key={d.id}
                    onClick={() => setSelectedDigest(d)}
                    className={`w-full text-left p-2.5 rounded-lg transition-colors ${
                      selectedDigest?.id === d.id ? 'bg-blue-900/30 border border-blue-700' : 'bg-slate-700/40 hover:bg-slate-700'
                    }`}
                  >
                    <div className="flex items-center justify-between mb-0.5">
                      <span className="text-white text-xs font-medium">{d.reporting_week || d.week_start}</span>
                      <StatusBadge status={d.status} />
                    </div>
                    <div className="text-slate-500 text-xs">v{d.version} · {new Date(d.created_at).toLocaleDateString()}</div>
                  </button>
                ))}
              </div>
            )}
          </Card>
        </div>

        {/* Right Panel: Digest Viewer */}
        <div className="xl:col-span-3">
          {!selectedDigest ? (
            <div className="flex items-center justify-center h-full">
              <EmptyState
                icon={FileText}
                title="No digest selected"
                description="Generate a new digest or select one from the history to view its contents."
              />
            </div>
          ) : (
            <div>
              <div className="flex items-center justify-between mb-4 flex-wrap gap-3">
                <div>
                  <h2 className="text-white font-semibold">
                    {selectedDigest.reporting_week || selectedDigest.week_start}
                    <span className="text-slate-400 font-normal text-sm ml-2">v{selectedDigest.version}</span>
                  </h2>
                  <div className="flex items-center gap-2 mt-0.5">
                    <StatusBadge status={selectedDigest.status} />
                    <span className="text-slate-500 text-xs">{new Date(selectedDigest.created_at).toLocaleString()}</span>
                  </div>
                </div>
                {selectedDigest.status === 'completed' && (
                  <button
                    onClick={() => handleDownload(selectedDigest.id)}
                    className="flex items-center gap-2 px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg text-sm transition-colors"
                  >
                    <FileDown size={14} />
                    Download PDF
                  </button>
                )}
              </div>

              {selectedDigest.status === 'failed' && (
                <div className="p-4 bg-red-900/20 border border-red-800/40 rounded-xl mb-4">
                  <p className="text-red-400 font-medium text-sm">Digest generation failed</p>
                  <p className="text-slate-400 text-xs mt-1">{selectedDigest.error_message || 'Unknown error'}</p>
                </div>
              )}

              {selectedDigest.status === 'completed' && selectedDigest.digest_content ? (
                <DigestViewer digest={selectedDigest} />
              ) : selectedDigest.status === 'generating' ? (
                <div className="flex flex-col items-center justify-center py-20 gap-4">
                  <LoadingSpinner size="lg" />
                  <p className="text-slate-400">Generating digest...</p>
                </div>
              ) : null}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
