'use client';

import { useEffect, useState } from 'react';
import api from '@/lib/api';
import { AlertTriangle, ShieldAlert, Activity, ChevronRight, Info } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function ContradictionPanel() {
  const [contradictions, setContradictions] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchContradictions = async () => {
    setLoading(true);
    try {
      const response = await api.post('/contradiction/analyze');
      setContradictions(response.data);
    } catch (error) {
      console.error('Analysis failed', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchContradictions();
    const interval = setInterval(fetchContradictions, 10000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between mb-4">
        <h4 className="text-[10px] font-mono text-forensic-muted uppercase tracking-[0.2em] flex items-center">
           <ShieldAlert className="w-3 h-3 mr-2 text-red-500" />
           Logic Violations
        </h4>
        {loading && <Activity className="w-3 h-3 text-forensic-accent animate-spin" />}
      </div>

      <div className="space-y-3">
        {contradictions.length === 0 && !loading && (
          <div className="p-6 border border-dashed border-forensic-border rounded-xl text-center">
             <p className="text-[9px] font-mono text-forensic-muted uppercase">No integrity violations detected</p>
          </div>
        )}

        {contradictions.map((con, i) => (
          <motion.div 
            key={i}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            className={`p-4 rounded-xl border relative overflow-hidden transition-all group cursor-help ${
              con.severity === 'critical' 
                ? 'bg-red-500/5 border-red-500/30' 
                : 'bg-orange-500/5 border-orange-500/30'
            }`}
          >
            <div className={`absolute left-0 top-0 bottom-0 w-1 ${con.severity === 'critical' ? 'bg-red-500' : 'bg-orange-500'}`} />
            
            <div className="flex items-start justify-between mb-2">
               <span className={`text-[8px] font-mono uppercase px-1.5 py-0.5 rounded border ${
                 con.severity === 'critical' ? 'border-red-500/30 text-red-400' : 'border-orange-500/30 text-orange-400'
               }`}>
                 {con.contradiction_type}
               </span>
               <span className="text-[8px] font-mono text-forensic-muted">CONF: {con.confidence * 100}%</span>
            </div>

            <p className="text-[11px] text-white/90 leading-relaxed font-mono">
              {con.description}
            </p>

            <div className="mt-3 pt-3 border-t border-white/5 flex items-center justify-between">
               <div className="flex -space-x-2">
                  {con.evidence_ids?.map((id: string, j: number) => (
                    <div key={j} className="w-5 h-5 rounded-full bg-forensic-bg border border-forensic-border flex items-center justify-center text-[8px] font-mono text-forensic-muted hover:z-10 hover:border-forensic-accent transition-all">
                       {j + 1}
                    </div>
                  ))}
               </div>
               <div className="flex items-center text-[8px] font-mono text-forensic-muted group-hover:text-white transition-colors">
                  RESOLVE <ChevronRight className="w-3 h-3 ml-1" />
               </div>
            </div>
          </motion.div>
        ))}
      </div>
      
      <button 
        onClick={fetchContradictions}
        className="w-full py-2 border border-forensic-border rounded-lg text-[9px] font-mono text-forensic-muted uppercase hover:text-white hover:border-forensic-accent/30 transition-all"
      >
        Manual Core Audit
      </button>
    </div>
  );
}
