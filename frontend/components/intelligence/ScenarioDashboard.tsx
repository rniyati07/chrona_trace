'use client';

import { useEffect, useState } from 'react';
import api from '@/lib/api';
import { Lightbulb, Share2, Compass, AlertCircle, Terminal, Info } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function ScenarioDashboard() {
  const [data, setData] = useState<any>(null);
  const [correlations, setCorrelations] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [scenarioRes, corrRes] = await Promise.all([
        api.get('/reasoning/scenarios'),
        api.get('/reasoning/correlations')
      ]);
      setData(scenarioRes.data);
      setCorrelations(corrRes.data);
    } catch (error) {
      console.error('Forensic reasoning failed', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  if (loading && !data) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-24 bg-forensic-surface rounded-xl border border-forensic-border" />
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="h-48 bg-forensic-surface rounded-xl border border-forensic-border" />
          <div className="h-48 bg-forensic-surface rounded-xl border border-forensic-border" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-12">
      {/* Global Forensic Summary - HUD Header Style */}
      {data?.global_summary && (
        <motion.div 
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          className="relative p-8 rounded-xl border-l-4 border-forensic-accent bg-gradient-to-r from-forensic-accent/10 to-transparent forensic-glass group"
        >
          <div className="flex items-start justify-between">
            <div className="space-y-4 max-w-3xl">
              <div className="flex items-center space-x-3">
                <div className="p-2 rounded bg-forensic-accent/20">
                  <Compass className="w-5 h-5 text-forensic-accent" />
                </div>
                <h3 className="text-xs font-mono text-forensic-accent uppercase tracking-[0.3em] glow-text">Executive Forensic Brief</h3>
              </div>
              <p className="text-lg font-medium text-white/90 leading-relaxed font-display italic">
                "{data.global_summary}"
              </p>
            </div>
            <div className="hidden lg:block text-right">
                <Terminal className="w-12 h-12 text-forensic-muted opacity-10 ml-auto mb-2" />
                <div className="text-[10px] font-mono text-forensic-muted uppercase leading-tight">
                  Status: Analysis Optimal<br/>
                  Confidence: 94.2%<br/>
                  Ref: CASE_ALPHA_01
                </div>
            </div>
          </div>
          <div className="absolute top-0 right-0 p-4">
             <Info className="w-4 h-4 text-forensic-muted opacity-20" />
          </div>
        </motion.div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Scenarios Section */}
        <div className="lg:col-span-8 space-y-6">
          <div className="flex items-center justify-between border-b border-forensic-border pb-4">
            <h2 className="text-sm font-mono text-white uppercase tracking-[0.2em] flex items-center">
              <div className="w-2 h-2 bg-forensic-accent mr-3" />
              Hypothesis Matrix
            </h2>
            <button 
              onClick={fetchData}
              className="text-[9px] font-mono text-forensic-muted hover:text-forensic-accent uppercase border border-forensic-border px-2 py-1 rounded transition-colors"
            >
              Recalculate Reasoning
            </button>
          </div>
          
          <div className="grid gap-4">
            {data?.scenarios?.map((scenario: any, idx: number) => (
              <motion.div 
                key={idx}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.1 }}
                className="intelligence-card group hover:bg-forensic-accent/[0.02]"
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="space-y-1">
                    <div className="flex items-center space-x-3">
                       <span className="text-[10px] font-mono text-forensic-accent">0{idx + 1}</span>
                       <h4 className="text-base font-bold text-white group-hover:text-forensic-accent transition-colors">{scenario.title}</h4>
                    </div>
                  </div>
                  <div className="flex space-x-1">
                    {scenario.supporting_evidence?.map((id: string, i: number) => (
                      <span key={i} className="text-[8px] bg-black/40 px-1.5 py-0.5 rounded text-forensic-muted border border-forensic-border font-mono">
                        SRC: {id.substring(0, 4)}
                      </span>
                    ))}
                  </div>
                </div>
                <p className="text-xs text-forensic-muted leading-relaxed mb-6 font-mono">
                  {scenario.narrative}
                </p>
                
                <div className="flex items-center justify-between pt-4 border-t border-forensic-border/50">
                  <div className="flex space-x-4">
                    {scenario.conflict_points?.map((pt: string, i: number) => (
                      <div key={i} className="flex items-center text-[9px] text-forensic-alert font-mono uppercase tracking-tighter">
                        <AlertCircle className="w-3 h-3 mr-1.5 shrink-0" />
                        <span>Pivot: {pt}</span>
                      </div>
                    ))}
                  </div>
                  <div className="text-[9px] font-mono text-forensic-muted uppercase">
                    Likelihood Score: <span className="text-white">82%</span>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Intelligence Observations & Correlations Sidebar */}
        <div className="lg:col-span-4 space-y-10">
          
          {/* Top Observations */}
          <section className="space-y-4">
            <h3 className="text-[10px] font-mono text-forensic-muted uppercase tracking-[0.2em] flex items-center">
              <Lightbulb className="w-3 h-3 mr-2 text-yellow-400" />
              Intelligence Pulses
            </h3>
            <div className="space-y-3">
              {data?.top_observations?.map((obs: string, i: number) => (
                <motion.div 
                  key={i}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: 0.5 + (i * 0.1) }}
                  className="p-4 rounded-lg bg-forensic-surface border border-forensic-border text-[10px] text-white/80 font-mono relative overflow-hidden group"
                >
                  <div className="absolute left-0 top-0 bottom-0 w-1 bg-forensic-accent/30" />
                  {obs}
                </motion.div>
              ))}
            </div>
          </section>

          {/* Entity Cross-Links */}
          <section className="space-y-4">
            <h3 className="text-[10px] font-mono text-forensic-muted uppercase tracking-[0.2em] flex items-center">
              <Share2 className="w-3 h-3 mr-2 text-forensic-accent" />
              Entity Overlaps
            </h3>
            <div className="space-y-3">
              {correlations.slice(0, 4).map((corr: any, i: number) => (
                <div key={i} className="p-4 rounded-lg border border-forensic-border bg-black/20 hover:border-forensic-accent/30 transition-all">
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-[10px] font-bold text-forensic-accent uppercase tracking-wider">{corr.entity}</span>
                    <span className="text-[9px] text-forensic-muted font-mono">{corr.count} Refs</span>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {corr.evidence_ids.map((id: string, j: number) => (
                      <span key={j} className="text-[8px] text-forensic-muted bg-forensic-surface px-1.5 py-0.5 rounded border border-forensic-border">
                        {id.substring(0, 6)}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </section>

        </div>
      </div>
    </div>
  );
}
