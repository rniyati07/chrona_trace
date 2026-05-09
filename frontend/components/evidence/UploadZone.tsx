'use client';

import { useState, useCallback } from 'react';
import { motion } from 'framer-motion';
import { Upload, FileText, Activity, ShieldAlert } from 'lucide-react';
import api from '@/lib/api';
import { useInvestigationStore } from '@/store/investigation';

export default function UploadZone() {
  const [isDragging, setIsDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const { setEvidenceList } = useInvestigationStore();

  const uploadFile = async (file: File) => {
    setUploading(true);
    setProgress(0);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('case_id', 'default_case');

    try {
      const response = await api.post('/evidence/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          if (progressEvent.total) {
            const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
            setProgress(percentCompleted);
          }
        },
      });

      if (response.data.status === 'uploaded') {
        const listResponse = await api.get('/evidence/list');
        setEvidenceList(listResponse.data);
      }
    } catch (error) {
      console.error('Upload failed', error);
    } finally {
      setUploading(false);
      setProgress(0);
    }
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      uploadFile(e.dataTransfer.files[0]);
    }
  }, []);

  return (
    <div className="w-full">
      <motion.div
        className={`relative border-2 border-dashed rounded-xl p-8 flex flex-col items-center justify-center transition-all duration-300 min-h-[160px] ${
          isDragging 
            ? 'border-forensic-accent bg-forensic-accent/5 shadow-[0_0_40px_rgba(0,229,255,0.1)]' 
            : 'border-forensic-border bg-black/40 hover:border-forensic-border/60'
        }`}
        onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
      >
        <input
          type="file"
          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
          onChange={(e) => e.target.files && uploadFile(e.target.files[0])}
          disabled={uploading}
        />
        
        {uploading ? (
          <div className="flex flex-col items-center space-y-4 w-full">
            <Activity className="w-10 h-10 text-forensic-accent animate-pulse" />
            <div className="text-center space-y-1">
              <p className="text-[10px] font-mono text-forensic-accent uppercase tracking-widest">Ingesting Evidence Packet</p>
              <p className="text-[8px] font-mono text-forensic-muted uppercase">{progress}% Compressed Transfer</p>
            </div>
            <div className="w-full max-w-[200px] h-1 bg-forensic-border rounded-full overflow-hidden">
              <motion.div 
                className="h-full bg-forensic-accent"
                initial={{ width: 0 }}
                animate={{ width: `${progress}%` }}
              />
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center space-y-4">
            <div className={`p-4 rounded-xl border transition-all duration-500 ${isDragging ? 'bg-forensic-accent/20 border-forensic-accent shadow-[0_0_20px_rgba(0,229,255,0.2)]' : 'bg-forensic-surface border-forensic-border'}`}>
              <Upload className={`w-6 h-6 transition-colors ${isDragging ? 'text-forensic-accent' : 'text-forensic-muted'}`} />
            </div>
            <div className="text-center space-y-1">
              <p className="text-xs font-mono text-white uppercase tracking-wider">Secure Data Drop</p>
              <p className="text-[9px] font-mono text-forensic-muted uppercase">PDF | MP4 | CSV | JPG</p>
            </div>
          </div>
        )}

        {/* Scanline Effect during drag */}
        {isDragging && <div className="absolute inset-0 overflow-hidden rounded-xl opacity-20"><div className="scanline" /></div>}
      </motion.div>
    </div>
  );
}
