'use client';

import { useEffect, useState } from 'react';
import { useInvestigationStore } from '@/store/investigation';
import api from '@/lib/api';
import { FileText, Video, FileJson, CheckCircle, Activity, ChevronDown, ChevronUp, Tag, TrendingUp, AlertCircle, Hash } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function EvidenceList() {
  const { evidenceList, setEvidenceList } = useInvestigationStore();
  const [expandedId, setExpandedId] = useState<string | null>(null);

  useEffect(() => {
    const fetchEvidence = async () => {
      try {
        const [evResponse, rankResponse] = await Promise.all([
          api.get('/evidence/list'),
          api.get('/reasoning/ranking')
        ]);
        
        const rankedEvidence = evResponse.data.map((ev: any) => {
          const rank = rankResponse.data.find((r: any) => r.evidence_id === ev.evidence_id);
          return { ...ev, forensic_rank: rank };
        });

        rankedEvidence.sort((a: any, b: any) => (b.forensic_rank?.score || 0) - (a.forensic_rank?.score || 0));
        setEvidenceList(rankedEvidence);
      } catch (error) {
        console.error('Failed to fetch evidence', error);
      }
    };
    fetchEvidence();
    const interval = setInterval(fetchEvidence, 5000);
    return () => clearInterval(interval);
  }, [setEvidenceList]);

  const getIcon = (type: string) => {
    switch (type) {
      case 'pdf': return <FileText className="w-4 h-4" />;
      case 'csv': return <FileJson className="w-4 h-4" />;
      case 'mp4': return <Video className="w-4 h-4" />;
      default: return <FileText className="w-4 h-4" />;
    }
  };
  
  const getEntityColor = (type: string) => {
    switch(type) {
        case 'weapon': return 'border-red-500/30 bg-red-500/5 text-red-400';
        case 'location': return 'border-cyan-500/30 bg-cyan-500/5 text-cyan-400';
        case 'timestamp': return 'border-blue-500/30 bg-blue-500/5 text-blue-400';
        default: return 'border-forensic-border bg-forensic-surface text-forensic-muted';
    }
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4">
        {evidenceList.map((evidence, idx) => (
          <motion.div 
            key={evidence.evidence_id}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: idx * 0.05 }}
            className={`group rounded-xl border transition-all duration-300 ${
              expandedId === evidence.evidence_id 
                ? 'border-forensic-accent bg-forensic-surface shadow-[0_0_30px_rgba(0,229,255,0.05)]' 
                : 'border-forensic-border bg-black/20 hover:border-forensic-accent/30'
            }`}
          >
            {/* Header Row */}
            <div 
                className="p-5 flex items-center justify-between cursor-pointer"
                onClick={() => setExpandedId(expandedId === evidence.evidence_id ? null : evidence.evidence_id)}
            >
              <div className="flex items-center space-x-6 flex-1">
                <div className="flex flex-col items-center">
                   <div className={`p-2.5 rounded-lg border transition-colors ${
                      expandedId === evidence.evidence_id ? 'border-forensic-accent text-forensic-accent' : 'border-forensic-border text-forensic-muted'
                   }`}>
                      {getIcon(evidence.file_type)}
                   </div>
                   <span className="text-[8px] font-mono mt-1 text-forensic-muted uppercase">{evidence.file_type}</span>
                </div>

                <div className="space-y-1 max-w-md">
                  <div className="flex items-center space-x-3">
                    <h4 className="text-sm font-display font-medium text-white truncate group-hover:text-forensic-accent transition-colors">
                        {evidence.file_metadata?.original_filename || evidence.evidence_id.substring(0,12)}
                    </h4>
                    {evidence.forensic_rank && (
                        <div className="flex items-center px-2 py-0.5 rounded border border-forensic-accent/20 bg-forensic-accent/5">
                           <TrendingUp className="w-3 h-3 text-forensic-accent mr-1.5" />
                           <span className="text-[9px] font-mono text-forensic-accent">P: {evidence.forensic_rank.score}</span>
                        </div>
                    )}
                  </div>
                  <div className="flex items-center space-x-4 text-[10px] font-mono text-forensic-muted uppercase">
                    <span className="flex items-center"><Hash className="w-3 h-3 mr-1" /> {evidence.evidence_id.substring(0,8)}</span>
                    <span>Type: {evidence.source_type}</span>
                  </div>
                </div>
              </div>

              <div className="flex items-center space-x-8">
                 <div className="hidden md:flex items-center space-x-6">
                    <div className="flex flex-col items-end">
                       <span className="text-[9px] font-mono text-forensic-muted uppercase">Status</span>
                       <span className={`text-[10px] font-bold uppercase tracking-wider ${
                          evidence.ingestion_status.includes('complete') ? 'text-forensic-safe' : 'text-forensic-accent animate-pulse'
                       }`}>
                         {evidence.ingestion_status.replace('_', ' ')}
                       </span>
                    </div>
                    <div className="flex flex-col items-end">
                       <span className="text-[9px] font-mono text-forensic-muted uppercase">Entities</span>
                       <span className="text-[10px] font-mono text-white">{evidence.entities?.length || 0} Found</span>
                    </div>
                 </div>
                 
                 <div className={`p-2 rounded-full transition-colors ${
                    expandedId === evidence.evidence_id ? 'bg-forensic-accent/20 text-forensic-accent' : 'text-forensic-muted'
                 }`}>
                    {expandedId === evidence.evidence_id ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                 </div>
              </div>
            </div>

            {/* Expanded Content */}
            <AnimatePresence>
                {expandedId === evidence.evidence_id && (
                    <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: 'auto', opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        className="overflow-hidden border-t border-forensic-border/50"
                    >
                        <div className="p-6 bg-black/40 grid grid-cols-1 md:grid-cols-12 gap-8">
                            
                            {/* Entity Stream */}
                            <div className="md:col-span-8 space-y-4">
                                <h5 className="text-[10px] font-mono text-forensic-muted uppercase tracking-[0.2em] mb-4 flex items-center">
                                   <Activity className="w-3 h-3 mr-2 text-forensic-accent" />
                                   Intelligence Extraction Stream
                                </h5>
                                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                                    {evidence.entities?.map((ent: any, i: number) => (
                                        <div key={i} className={`p-3 rounded-lg border flex flex-col space-y-2 transition-all hover:scale-[1.02] ${getEntityColor(ent.entity_type)}`}>
                                            <div className="flex justify-between items-center">
                                                <span className="text-[9px] uppercase font-bold tracking-widest">{ent.entity_type}</span>
                                                <span className="text-[8px] font-mono opacity-60">CONF: {(ent.confidence * 100).toFixed(0)}%</span>
                                            </div>
                                            <p className="text-xs font-medium leading-tight">{ent.value}</p>
                                        </div>
                                    ))}
                                    {(!evidence.entities || evidence.entities.length === 0) && (
                                        <div className="col-span-2 p-8 border border-dashed border-forensic-border rounded-lg text-center">
                                            <p className="text-xs text-forensic-muted font-mono uppercase">Scanning for entities...</p>
                                        </div>
                                    )}
                                </div>
                            </div>

                            {/* Analysis Meta */}
                            <div className="md:col-span-4 space-y-6">
                                <div className="space-y-4">
                                    <h5 className="text-[10px] font-mono text-forensic-muted uppercase tracking-[0.2em]">Forensic Metadata</h5>
                                    <div className="space-y-2">
                                        <div className="flex justify-between p-2 rounded bg-forensic-surface text-[10px] font-mono">
                                            <span className="text-forensic-muted">OCR Source:</span>
                                            <span className="text-white">{evidence.file_metadata?.ocr_source || 'Standard Parser'}</span>
                                        </div>
                                        <div className="flex justify-between p-2 rounded bg-forensic-surface text-[10px] font-mono">
                                            <span className="text-forensic-muted">Model:</span>
                                            <span className="text-white">Meta-Llama-3</span>
                                        </div>
                                        {evidence.forensic_rank && (
                                            <div className="mt-4 p-3 rounded-lg border border-forensic-accent/30 bg-forensic-accent/5">
                                                <div className="flex items-center text-forensic-accent text-[10px] font-bold uppercase mb-2">
                                                    <AlertCircle className="w-3 h-3 mr-2" />
                                                    Investigation Impact
                                                </div>
                                                <p className="text-[10px] text-white/80 leading-relaxed font-mono">
                                                   Score: {evidence.forensic_rank.score} - {evidence.forensic_rank.explanation}
                                                </p>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            </div>

                        </div>
                    </motion.div>
                )}
            </AnimatePresence>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
