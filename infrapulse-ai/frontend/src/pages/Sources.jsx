import React, { useEffect, useState, useRef } from 'react';
import { Upload, Trash2, FileText, FileSpreadsheet, File, RefreshCw, CheckCircle, XCircle, Clock, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import { getProjects, getDocuments, uploadDocument, deleteDocument } from '../services/api';
import { Card, StatusBadge, LoadingSpinner, EmptyState } from '../components/UI';

const FILE_ICONS = {
  pdf: { icon: FileText, color: 'text-red-400' },
  docx: { icon: File, color: 'text-blue-400' },
  xlsx: { icon: FileSpreadsheet, color: 'text-green-400' },
};

function StatusIcon({ status }) {
  const map = {
    uploaded: <Clock size={14} className="text-slate-400" />,
    processing: <div className="w-3.5 h-3.5 border-2 border-blue-400 border-t-transparent rounded-full animate-spin" />,
    processed: <CheckCircle size={14} className="text-green-400" />,
    failed: <XCircle size={14} className="text-red-400" />,
  };
  return map[status] || <AlertCircle size={14} className="text-slate-400" />;
}

export default function Sources() {
  const [projects, setProjects] = useState([]);
  const [selectedProject, setSelectedProject] = useState('');
  const [documents, setDocuments] = useState([]);
  const [reportingWeek, setReportingWeek] = useState('');
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef(null);
  const pollRef = useRef(null);

  useEffect(() => {
    getProjects().then(r => {
      setProjects(r.data);
      if (r.data.length > 0) setSelectedProject(String(r.data[0].id));
    });
  }, []);

  const loadDocs = async () => {
    if (!selectedProject) return;
    setLoading(true);
    try {
      const res = await getDocuments(selectedProject);
      setDocuments(res.data);
    } catch {
      toast.error('Failed to load documents');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedProject) loadDocs();
  }, [selectedProject]);

  // Poll for processing status updates
  useEffect(() => {
    const hasProcessing = documents.some(d => d.processing_status === 'processing' || d.processing_status === 'uploaded');
    if (hasProcessing) {
      pollRef.current = setTimeout(loadDocs, 3000);
    }
    return () => clearTimeout(pollRef.current);
  }, [documents]);

  const handleFiles = async (files) => {
    if (!selectedProject) {
      toast.error('Please select a project first');
      return;
    }
    setUploading(true);
    let success = 0, fail = 0;
    for (const file of Array.from(files)) {
      const ext = file.name.split('.').pop().toLowerCase();
      if (!['pdf', 'docx', 'xlsx'].includes(ext)) {
        toast.error(`${file.name}: Unsupported format`);
        fail++;
        continue;
      }
      try {
        await uploadDocument(selectedProject, file, reportingWeek || null);
        success++;
      } catch (err) {
        toast.error(`${file.name}: ${err.response?.data?.detail || 'Upload failed'}`);
        fail++;
      }
    }
    setUploading(false);
    if (success > 0) {
      toast.success(`${success} file${success > 1 ? 's' : ''} uploaded. Processing started.`);
      loadDocs();
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    handleFiles(e.dataTransfer.files);
  };

  const handleDelete = async (doc) => {
    if (!window.confirm(`Remove "${doc.filename}"?`)) return;
    try {
      await deleteDocument(doc.id);
      toast.success('Document removed');
      loadDocs();
    } catch {
      toast.error('Delete failed');
    }
  };

  const FileIcon = ({ type }) => {
    const { icon: Icon, color } = FILE_ICONS[type] || { icon: File, color: 'text-slate-400' };
    return <Icon size={16} className={color} />;
  };

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Sources & Documents</h1>
        <p className="text-slate-400 text-sm mt-1">Upload project documents for analysis and digest generation</p>
      </div>

      {/* Controls */}
      <Card>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Project</label>
            <select
              value={selectedProject}
              onChange={e => setSelectedProject(e.target.value)}
              className="w-full bg-slate-900 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm focus:border-blue-500 focus:outline-none"
            >
              {projects.map(p => (
                <option key={p.id} value={String(p.id)}>{p.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Reporting Week (optional)</label>
            <input
              type="text"
              placeholder="e.g. 2026-W47"
              value={reportingWeek}
              onChange={e => setReportingWeek(e.target.value)}
              className="w-full bg-slate-900 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm focus:border-blue-500 focus:outline-none"
            />
            <p className="text-xs text-slate-500 mt-1">Leave blank to auto-detect from document</p>
          </div>
          <div className="flex items-end">
            <button
              onClick={loadDocs}
              className="flex items-center gap-2 px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg text-sm transition-colors"
            >
              <RefreshCw size={14} />
              Refresh
            </button>
          </div>
        </div>
      </Card>

      {/* Drop Zone */}
      <div
        onDragOver={e => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-colors ${
          dragOver ? 'border-blue-500 bg-blue-900/10' : 'border-slate-600 hover:border-slate-500'
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.docx,.xlsx"
          className="hidden"
          onChange={e => handleFiles(e.target.files)}
        />
        {uploading ? (
          <div className="flex flex-col items-center gap-3">
            <LoadingSpinner />
            <p className="text-slate-400 text-sm">Uploading files...</p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-3">
            <div className="p-4 bg-slate-800 rounded-full">
              <Upload size={28} className="text-slate-400" />
            </div>
            <div>
              <p className="text-white font-medium">Drop files here or click to upload</p>
              <p className="text-slate-400 text-sm mt-1">Supports PDF, DOCX, XLSX — Max 50MB per file</p>
            </div>
          </div>
        )}
      </div>

      {/* Documents List */}
      {selectedProject && (
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-white font-semibold">
              Documents
              {documents.length > 0 && <span className="text-slate-400 font-normal text-sm ml-2">({documents.length})</span>}
            </h2>
          </div>

          {loading ? (
            <div className="flex justify-center py-8"><LoadingSpinner /></div>
          ) : documents.length === 0 ? (
            <EmptyState
              icon={FileText}
              title="No documents yet"
              description="Upload project reports, contractor updates, financial reports, and other documents."
            />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-slate-400 text-xs uppercase border-b border-slate-700">
                    <th className="pb-3 text-left">Document</th>
                    <th className="pb-3 text-left">Type</th>
                    <th className="pb-3 text-left">Reporting Week</th>
                    <th className="pb-3 text-left">Status</th>
                    <th className="pb-3 text-left">Pages</th>
                    <th className="pb-3 text-left">Uploaded</th>
                    <th className="pb-3"></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-700/50">
                  {documents.map(doc => (
                    <tr key={doc.id} className="text-slate-300 hover:bg-slate-700/20">
                      <td className="py-3">
                        <div className="flex items-center gap-2">
                          <FileIcon type={doc.file_type} />
                          <span className="text-white text-xs font-medium max-w-[200px] truncate" title={doc.filename}>
                            {doc.filename}
                          </span>
                        </div>
                        {doc.error_message && (
                          <p className="text-red-400 text-xs mt-0.5 ml-6">{doc.error_message}</p>
                        )}
                      </td>
                      <td className="py-3">
                        <span className="uppercase text-xs text-slate-400 font-medium">{doc.file_type}</span>
                      </td>
                      <td className="py-3 text-slate-400 text-xs">{doc.reporting_week || '—'}</td>
                      <td className="py-3">
                        <div className="flex items-center gap-1.5">
                          <StatusIcon status={doc.processing_status} />
                          <StatusBadge status={doc.processing_status} />
                        </div>
                      </td>
                      <td className="py-3 text-slate-400 text-xs">{doc.page_count || '—'}</td>
                      <td className="py-3 text-slate-400 text-xs">
                        {new Date(doc.uploaded_at).toLocaleDateString()}
                      </td>
                      <td className="py-3">
                        <button
                          onClick={() => handleDelete(doc)}
                          className="p-1.5 text-slate-500 hover:text-red-400 hover:bg-slate-700 rounded transition-colors"
                        >
                          <Trash2 size={13} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      )}
    </div>
  );
}
