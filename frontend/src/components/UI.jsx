import React from 'react';
import { AlertTriangle, TrendingUp, TrendingDown, Minus } from 'lucide-react';

export function StatusBadge({ status }) {
  const map = {
    'On Track': 'bg-green-900/40 text-green-400 border border-green-700',
    'At Risk': 'bg-amber-900/40 text-amber-400 border border-amber-700',
    'Delayed': 'bg-amber-900/40 text-amber-400 border border-amber-700',
    'Critical': 'bg-red-900/40 text-red-400 border border-red-700',
    'completed': 'bg-green-900/40 text-green-400 border border-green-700',
    'generating': 'bg-blue-900/40 text-blue-400 border border-blue-700',
    'failed': 'bg-red-900/40 text-red-400 border border-red-700',
    'uploaded': 'bg-slate-700 text-slate-300',
    'processing': 'bg-blue-900/40 text-blue-400 border border-blue-700',
    'processed': 'bg-green-900/40 text-green-400 border border-green-700',
  };
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium ${map[status] || 'bg-slate-700 text-slate-300'}`}>
      {status}
    </span>
  );
}

export function SeverityBadge({ severity }) {
  const map = {
    high: 'bg-red-900/40 text-red-400 border border-red-700',
    medium: 'bg-amber-900/40 text-amber-400 border border-amber-700',
    low: 'bg-green-900/40 text-green-400 border border-green-700',
  };
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium ${map[severity?.toLowerCase()] || 'bg-slate-700 text-slate-300'}`}>
      {severity || 'N/A'}
    </span>
  );
}

export function Card({ children, className = '' }) {
  return (
    <div className={`bg-slate-800 border border-slate-700 rounded-xl p-5 ${className}`}>
      {children}
    </div>
  );
}

export function StatCard({ icon: Icon, label, value, sub, color = 'blue' }) {
  const colors = {
    blue: 'text-blue-400 bg-blue-900/30',
    green: 'text-green-400 bg-green-900/30',
    amber: 'text-amber-400 bg-amber-900/30',
    red: 'text-red-400 bg-red-900/30',
    purple: 'text-purple-400 bg-purple-900/30',
  };
  return (
    <Card>
      <div className="flex items-center justify-between mb-3">
        <span className="text-slate-400 text-sm">{label}</span>
        <div className={`p-2 rounded-lg ${colors[color]}`}>
          <Icon size={16} className={colors[color].split(' ')[0]} />
        </div>
      </div>
      <div className="text-2xl font-bold text-white">{value}</div>
      {sub && <div className="text-xs text-slate-500 mt-1">{sub}</div>}
    </Card>
  );
}

export function LoadingSpinner({ size = 'md' }) {
  const sizes = { sm: 'w-4 h-4', md: 'w-8 h-8', lg: 'w-12 h-12' };
  return (
    <div className={`${sizes[size]} border-2 border-blue-500 border-t-transparent rounded-full animate-spin`} />
  );
}

export function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <div className="p-4 bg-slate-800 rounded-full mb-4">
        <Icon size={32} className="text-slate-500" />
      </div>
      <h3 className="text-white font-semibold text-lg mb-2">{title}</h3>
      <p className="text-slate-400 text-sm max-w-sm">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export function SectionHeader({ title, description }) {
  return (
    <div className="mb-1">
      <h2 className="text-white font-semibold text-base">{title}</h2>
      {description && <p className="text-slate-400 text-sm mt-0.5">{description}</p>}
    </div>
  );
}
