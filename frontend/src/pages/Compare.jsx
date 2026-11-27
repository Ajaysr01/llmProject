import React, { useEffect, useState } from 'react';
import { GitCompare, ArrowRight, AlertTriangle, TrendingUp, Clock, CheckCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import { getProjects, getDigests, compareDigests } from '../services/api';
import { Card, SeverityBadge, LoadingSpinner, EmptyState } from '../components/UI';

export default function Compare() {
  const [projects, setProjects] = useState([]);
  const [selectedProject, setSelectedProject] = useState('');
  const [digests, setDigests] = useState([]);
  const [digestA, setDigestA] = useState('');
  const [digestB, setDigestB] = useState('');
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getProjects().then(r => {
      setProjects(r.data);
      if (r.data.length > 0) setSelectedProject(String(r.data[0].id));
    });
  }, []);

  useEffect(() => {
    if (!selectedProject) return;
    setComparison(null);
    getDigests(selectedProject).then(r => {
      const completed = (r.data || [])
        .filter(d => d.status === 'completed')
        .sort((a, b) => new Date(a.created_at) - new Date(b.created_at));
      setDigests(completed);
      if (completed.length >= 2) {
        setDigestA(String(completed[completed.length - 2].id));
        setDigestB(String(completed[completed.length - 1].id));
      } else {
        setDigestA('');
        setDigestB('');
      }
    });
  }, [selectedProject]);

  const handleCompare = async () => {
    if (!digestA || !digestB || digestA === digestB) {
      toast.error('Please select two different completed digests');
      return;
    }
    setLoading(true);
    try {
      const res = await compareDigests(selectedProject, Number(digestA), Number(digestB));
      setComparison(res.data);
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Comparison failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Digest Comparison</h1>
        <p className="text-slate-400 text-sm mt-1">Compare two reporting periods side-by-side to track temporal changes</p>
      </div>

      <Card>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 items-end">
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Project</label>
            <select
              value={selectedProject}
              onChange={e => setSelectedProject(e.target.value)}
              className="w-full bg-slate-900 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm focus:border-blue-500 focus:outline-none"
            >
              {projects.map(p => <option key={p.id} value={String(p.id)}>{p.name}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Baseline Period (A)</label>
            <select
              value={digestA}
              onChange={e => setDigestA(e.target.value)}
              className="w-full bg-slate-900 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm focus:border-blue-500 focus:outline-none"
            >
              <option value="">Select period A</option>
              {digests.map(d => (
                <option key={d.id} value={String(d.id)}>
                  {d.reporting_week || d.week_start} (v{d.version})
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Target Period (B)</label>
            <select
              value={digestB}
              onChange={e => setDigestB(e.target.value)}
              className="w-full bg-slate-900 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm focus:border-blue-500 focus:outline-none"
            >
              <option value="">Select period B</option>
              {digests.map(d => (
                <option key={d.id} value={String(d.id)}>
                  {d.reporting_week || d.week_start} (v{d.version})
                </option>
              ))}
            </select>
          </div>
          <button
            onClick={handleCompare}
            disabled={loading || digests.length < 2}
            className="flex items-center justify-center gap-2 py-2 px-4 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white rounded-lg text-sm font-medium transition-colors"
          >
            <GitCompare size={15} />
            Compare Periods
          </button>
        </div>
      </Card>

      {loading ? (
        <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>
      ) : digests.length < 2 ? (
        <EmptyState
          icon={GitCompare}
          title="Need at least 2 completed digests"
          description="Generate weekly digests for at least two reporting periods on this project to compare them."
        />
      ) : !comparison ? (
        <EmptyState
          icon={GitCompare}
          title="Select two periods and click Compare"
          description="View status transitions, newly introduced risks, developments, and unresolved issues."
        />
      ) : (
        <div className="space-y-6">
          {/* Status Comparison */}
          <Card>
            <h2 className="text-white font-semibold mb-4 flex items-center gap-2">
              <TrendingUp size={16} className="text-blue-400" />
              Overall Status Transition
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-center">
              <div className="p-4 bg-slate-900/50 rounded-lg border border-slate-700">
                <div className="text-xs text-slate-400 mb-1">Period A: {comparison.period_a.reporting_week}</div>
                <div className="text-lg font-bold text-white">
                  {comparison.status_change.period_a?.status || 'N/A'}
                </div>
                {comparison.status_change.period_a?.current_completion_percentage != null && (
                  <div className="text-sm text-blue-400 mt-1">
                    Completion: {comparison.status_change.period_a.current_completion_percentage}%
                  </div>
                )}
              </div>
              <div className="flex justify-center">
                <ArrowRight size={24} className="text-blue-500" />
              </div>
              <div className="p-4 bg-slate-900/50 rounded-lg border border-slate-700">
                <div className="text-xs text-slate-400 mb-1">Period B: {comparison.period_b.reporting_week}</div>
                <div className="text-lg font-bold text-white">
                  {comparison.status_change.period_b?.status || 'N/A'}
                </div>
                {comparison.status_change.period_b?.current_completion_percentage != null && (
                  <div className="text-sm text-green-400 mt-1">
                    Completion: {comparison.status_change.period_b.current_completion_percentage}%
                  </div>
                )}
              </div>
            </div>
          </Card>

          {/* Risks in Period B */}
          <Card>
            <h2 className="text-white font-semibold mb-4 flex items-center gap-2">
              <AlertTriangle size={16} className="text-red-400" />
              New & Escalating Risks in {comparison.period_b.reporting_week}
            </h2>
            {(comparison.new_risks_in_b || []).length === 0 ? (
              <p className="text-slate-400 text-sm">No new or escalating risks reported in Period B.</p>
            ) : (
              <div className="space-y-3">
                {comparison.new_risks_in_b.map((r, i) => (
                  <div key={i} className="p-3 bg-red-900/20 border border-red-800/40 rounded-lg">
                    <div className="flex items-center gap-2 mb-1">
                      <SeverityBadge severity={r.severity} />
                      <span className="text-xs text-slate-400 uppercase">{r.status}</span>
                    </div>
                    <div className="text-white text-sm">{r.risk}</div>
                    {r.impact && <div className="text-slate-400 text-xs mt-1">Impact: {r.impact}</div>}
                  </div>
                ))}
              </div>
            )}
          </Card>

          {/* Side-by-side Developments */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <h3 className="text-white font-semibold mb-3">Developments — {comparison.period_a.reporting_week}</h3>
              <div className="space-y-2">
                {(comparison.developments_a || []).map((d, i) => (
                  <div key={i} className="p-2.5 bg-slate-900/40 rounded border border-slate-700/60">
                    <div className="text-white text-sm font-medium">{d.title}</div>
                    <div className="text-slate-400 text-xs mt-0.5">{d.description}</div>
                  </div>
                ))}
              </div>
            </Card>
            <Card>
              <h3 className="text-white font-semibold mb-3">Developments — {comparison.period_b.reporting_week}</h3>
              <div className="space-y-2">
                {(comparison.developments_b || []).map((d, i) => (
                  <div key={i} className="p-2.5 bg-slate-900/40 rounded border border-slate-700/60">
                    <div className="text-white text-sm font-medium">{d.title}</div>
                    <div className="text-slate-400 text-xs mt-0.5">{d.description}</div>
                  </div>
                ))}
              </div>
            </Card>
          </div>

          {/* Unresolved Issues Comparison */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                <Clock size={14} className="text-amber-400" />
                Unresolved — {comparison.period_a.reporting_week}
              </h3>
              <div className="space-y-2">
                {(comparison.unresolved_a || []).length === 0 ? (
                  <p className="text-slate-500 text-sm">None</p>
                ) : (
                  comparison.unresolved_a.map((u, i) => (
                    <div key={i} className="p-2.5 bg-amber-900/15 border border-amber-800/30 rounded text-sm text-slate-200">
                      {u.issue}
                    </div>
                  ))
                )}
              </div>
            </Card>
            <Card>
              <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                <Clock size={14} className="text-amber-400" />
                Unresolved — {comparison.period_b.reporting_week}
              </h3>
              <div className="space-y-2">
                {(comparison.unresolved_b || []).length === 0 ? (
                  <p className="text-slate-500 text-sm">None</p>
                ) : (
                  comparison.unresolved_b.map((u, i) => (
                    <div key={i} className="p-2.5 bg-amber-900/15 border border-amber-800/30 rounded text-sm text-slate-200">
                      {u.issue}
                    </div>
                  ))
                )}
              </div>
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}
