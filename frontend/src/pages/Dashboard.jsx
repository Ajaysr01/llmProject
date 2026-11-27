import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  FolderOpen, FileText, AlertTriangle, TrendingUp,
  RefreshCw, ExternalLink, Clock
} from 'lucide-react';
import { getDashboardStats, getProjects, getDigests } from '../services/api';
import { StatCard, Card, StatusBadge, LoadingSpinner, EmptyState } from '../components/UI';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [projects, setProjects] = useState([]);
  const [recentDigests, setRecentDigests] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const [statsRes, projectsRes] = await Promise.all([
          getDashboardStats(),
          getProjects(),
        ]);
        setStats(statsRes.data);
        const projs = projectsRes.data;
        setProjects(projs);

        // Get recent digests from first few projects
        const digestPromises = projs.slice(0, 3).map(p => getDigests(p.id));
        const digestResults = await Promise.allSettled(digestPromises);
        const allDigests = digestResults
          .filter(r => r.status === 'fulfilled')
          .flatMap((r, i) => (r.value.data || []).map(d => ({ ...d, project_name: projs[i]?.name })))
          .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
          .slice(0, 5);
        setRecentDigests(allDigests);
      } catch (err) {
        console.error('Dashboard load failed:', err);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  const hasData = projects.length > 0;

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Dashboard</h1>
          <p className="text-slate-400 text-sm mt-1">Infrastructure Intelligence Overview</p>
        </div>
        <button
          onClick={() => window.location.reload()}
          className="flex items-center gap-2 px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg text-sm transition-colors"
        >
          <RefreshCw size={14} />
          Refresh
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          icon={FolderOpen}
          label="Projects Monitored"
          value={stats?.total_projects ?? 0}
          color="blue"
        />
        <StatCard
          icon={FileText}
          label="Documents Processed"
          value={stats?.documents_processed ?? 0}
          color="green"
        />
        <StatCard
          icon={TrendingUp}
          label="Digests Generated"
          value={stats?.weekly_digests_generated ?? 0}
          color="purple"
        />
        <StatCard
          icon={AlertTriangle}
          label="High Risk Items"
          value={stats?.high_risk_items ?? 0}
          color="red"
        />
      </div>

      {!hasData ? (
        <EmptyState
          icon={FolderOpen}
          title="No projects yet"
          description="Create your first infrastructure project to get started with automated weekly digests."
          action={
            <Link
              to="/projects"
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm font-medium transition-colors"
            >
              Create Project
            </Link>
          }
        />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Projects Table */}
          <div className="lg:col-span-2">
            <Card>
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-white font-semibold">Projects Overview</h2>
                <Link to="/projects" className="text-blue-400 hover:text-blue-300 text-sm flex items-center gap-1">
                  View all <ExternalLink size={12} />
                </Link>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-slate-400 text-xs uppercase border-b border-slate-700">
                      <th className="pb-3 text-left">Project</th>
                      <th className="pb-3 text-left">Location</th>
                      <th className="pb-3 text-left">Created</th>
                      <th className="pb-3 text-left">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-700">
                    {projects.slice(0, 6).map((project) => (
                      <tr key={project.id} className="text-slate-300">
                        <td className="py-3 font-medium text-white">{project.name}</td>
                        <td className="py-3 text-slate-400">{project.location || '—'}</td>
                        <td className="py-3 text-slate-400">
                          {new Date(project.created_at).toLocaleDateString()}
                        </td>
                        <td className="py-3">
                          <Link
                            to={`/projects/${project.id}`}
                            className="text-blue-400 hover:text-blue-300 text-xs flex items-center gap-1"
                          >
                            Open <ExternalLink size={10} />
                          </Link>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </div>

          {/* Recent Digests */}
          <div>
            <Card>
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-white font-semibold">Recent Digests</h2>
                <Link to="/digests" className="text-blue-400 hover:text-blue-300 text-sm">
                  View all
                </Link>
              </div>
              {recentDigests.length === 0 ? (
                <p className="text-slate-400 text-sm">No digests generated yet.</p>
              ) : (
                <div className="space-y-3">
                  {recentDigests.map((digest) => (
                    <div key={digest.id} className="p-3 bg-slate-700/50 rounded-lg">
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-white text-sm font-medium truncate">{digest.project_name}</span>
                        <StatusBadge status={digest.status} />
                      </div>
                      <div className="text-slate-400 text-xs flex items-center gap-1">
                        <Clock size={10} />
                        {digest.reporting_week || `${digest.week_start} → ${digest.week_end}`}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}
