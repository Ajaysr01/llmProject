import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Brain, AlertTriangle, TrendingUp, TrendingDown, Minus, FileText, RefreshCw } from 'lucide-react';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend
} from 'recharts';
import { getProjects, getProjectUpdates, getDocuments } from '../services/api';
import { Card, SeverityBadge, StatusBadge, LoadingSpinner, EmptyState } from '../components/UI';

const EVENT_TYPE_LABELS = {
  progress_update: 'Progress Update',
  budget_change: 'Budget Change',
  milestone_completion: 'Milestone',
  schedule_deviation: 'Schedule Deviation',
  delay: 'Delay',
  material_issue: 'Material Issue',
  contractor_update: 'Contractor Update',
  regulatory_approval: 'Regulatory',
  environmental_issue: 'Environmental',
  safety_issue: 'Safety',
  decision: 'Decision',
  action_item: 'Action Item',
  new_risk: 'New Risk',
  resolved_risk: 'Resolved Risk',
};

export default function Intelligence() {
  const [searchParams] = useSearchParams();
  const [projects, setProjects] = useState([]);
  const [selectedProject, setSelectedProject] = useState(searchParams.get('project') || '');
  const [updates, setUpdates] = useState([]);
  const [loading, setLoading] = useState(false);
  const [chartData, setChartData] = useState([]);

  useEffect(() => {
    getProjects().then(r => {
      setProjects(r.data);
      if (!selectedProject && r.data.length > 0) setSelectedProject(String(r.data[0].id));
    });
  }, []);

  useEffect(() => {
    if (!selectedProject) return;
    setLoading(true);
    getProjectUpdates(selectedProject)
      .then(r => {
        const all = r.data || [];
        setUpdates(all);
        // Build progress chart from progress_update events
        const progressMap = {};
        all.forEach(u => {
          if (u.event_type === 'progress_update' && u.current_value && u.reporting_week) {
            const pct = parseFloat(u.current_value.replace('%', ''));
            if (!isNaN(pct)) {
              progressMap[u.reporting_week] = pct;
            }
          }
        });
        const chartRows = Object.entries(progressMap)
          .sort(([a], [b]) => a.localeCompare(b))
          .map(([week, pct]) => ({ week, completion: pct }));
        setChartData(chartRows);
      })
      .catch(() => setUpdates([]))
      .finally(() => setLoading(false));
  }, [selectedProject]);

  const risks = updates.filter(u => ['new_risk', 'material_issue', 'delay', 'schedule_deviation', 'environmental_issue', 'safety_issue'].includes(u.event_type));
  const highRisks = risks.filter(u => u.severity === 'high');
  const recentUpdates = [...updates].sort((a, b) => new Date(b.created_at) - new Date(a.created_at)).slice(0, 20);

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Project Intelligence</h1>
          <p className="text-slate-400 text-sm mt-1">Extracted updates, risks, and progress analysis</p>
        </div>
        <div className="flex items-center gap-3">
          <select
            value={selectedProject}
            onChange={e => setSelectedProject(e.target.value)}
            className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-white text-sm focus:border-blue-500 focus:outline-none"
          >
            {projects.map(p => <option key={p.id} value={String(p.id)}>{p.name}</option>)}
          </select>
          <button onClick={() => setSelectedProject(selectedProject)} className="p-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg transition-colors">
            <RefreshCw size={14} />
          </button>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Total Updates', value: updates.length, color: 'text-blue-400' },
          { label: 'High Risk Items', value: highRisks.length, color: 'text-red-400' },
          { label: 'Active Risks', value: risks.length, color: 'text-amber-400' },
          { label: 'Latest Progress', value: chartData.length > 0 ? `${chartData[chartData.length - 1]?.completion}%` : '—', color: 'text-green-400' },
        ].map(item => (
          <Card key={item.label}>
            <div className="text-slate-400 text-xs mb-2">{item.label}</div>
            <div className={`text-2xl font-bold ${item.color}`}>{item.value}</div>
          </Card>
        ))}
      </div>

      {/* Progress Chart */}
      {chartData.length > 1 && (
        <Card>
          <h2 className="text-white font-semibold mb-4">Historical Progress (%)</h2>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="week" tick={{ fill: '#94a3b8', fontSize: 11 }} />
              <YAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 11 }} tickFormatter={v => `${v}%`} />
              <Tooltip
                contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: 8 }}
                labelStyle={{ color: '#e2e8f0' }}
                itemStyle={{ color: '#60a5fa' }}
                formatter={v => [`${v}%`, 'Completion']}
              />
              <Line type="monotone" dataKey="completion" stroke="#3b82f6" strokeWidth={2} dot={{ fill: '#3b82f6', r: 4 }} />
            </LineChart>
          </ResponsiveContainer>
        </Card>
      )}

      {loading ? (
        <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>
      ) : updates.length === 0 ? (
        <EmptyState
          icon={Brain}
          title="No extracted updates"
          description="Upload and process documents for this project to see extracted updates and intelligence here."
        />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* High Risk Items */}
          {highRisks.length > 0 && (
            <Card>
              <h2 className="text-white font-semibold mb-4 flex items-center gap-2">
                <AlertTriangle size={16} className="text-red-400" />
                High Risk Items
              </h2>
              <div className="space-y-3">
                {highRisks.map(u => (
                  <div key={u.id} className="p-3 bg-red-900/20 border border-red-800/40 rounded-lg">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-xs text-red-400 font-medium">{EVENT_TYPE_LABELS[u.event_type] || u.event_type}</span>
                      <span className="text-xs text-slate-500">{u.reporting_week}</span>
                    </div>
                    <p className="text-white text-sm">{u.description}</p>
                    {u.impact && <p className="text-slate-400 text-xs mt-1">Impact: {u.impact}</p>}
                    {u.evidence_filename && (
                      <p className="text-slate-500 text-xs mt-1">Source: {u.evidence_filename}{u.evidence_page ? `, p.${u.evidence_page}` : ''}</p>
                    )}
                  </div>
                ))}
              </div>
            </Card>
          )}

          {/* All Updates */}
          <Card className={highRisks.length > 0 ? '' : 'lg:col-span-2'}>
            <h2 className="text-white font-semibold mb-4">Recent Extracted Updates</h2>
            <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
              {recentUpdates.map(u => (
                <div key={u.id} className="p-3 bg-slate-700/40 rounded-lg">
                  <div className="flex items-center justify-between mb-1 flex-wrap gap-1">
                    <span className="text-xs text-slate-400 font-medium">{EVENT_TYPE_LABELS[u.event_type] || u.event_type}</span>
                    <div className="flex items-center gap-2">
                      {u.severity && <SeverityBadge severity={u.severity} />}
                      <span className="text-xs text-slate-500">{u.reporting_week || '—'}</span>
                    </div>
                  </div>
                  <p className="text-white text-sm">{u.description}</p>
                  {(u.previous_value || u.current_value) && (
                    <div className="text-xs text-slate-400 mt-1 flex items-center gap-2">
                      {u.previous_value && <span>Before: <span className="text-slate-200">{u.previous_value}</span></span>}
                      {u.current_value && <span>→ Now: <span className="text-blue-300">{u.current_value}</span></span>}
                    </div>
                  )}
                  {u.evidence_filename && (
                    <p className="text-slate-500 text-xs mt-1">📄 {u.evidence_filename}{u.evidence_page ? ` p.${u.evidence_page}` : ''}</p>
                  )}
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
