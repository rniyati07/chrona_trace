'use client';

import { useState } from 'react';
import UploadZone from '@/components/evidence/UploadZone';
import EvidenceList from '@/components/evidence/EvidenceList';
import TimelineView from '@/components/timeline/TimelineView';
import ContradictionPanel from '@/components/intelligence/ContradictionPanel';
import InvestigativeAssistant from '@/components/intelligence/InvestigativeAssistant';
import ScenarioDashboard from '@/components/intelligence/ScenarioDashboard';
import { Activity, Shield, ShieldAlert, Cpu, Database, Eye } from 'lucide-react';
import { motion } from 'framer-motion';

export default function Home() {
  const [activeTab, setActiveTab] = useState<'intelligence' | 'locker' | 'timeline'>('intelligence');

  return (
    <main className="min-h-screen bg-forensic-bg text-white selection:bg-forensic-accent/30 flex flex-col">
      {/* Top HUD */}
      <header className="h-16 border-b border-forensic-border bg-black/40 backdrop-blur-md flex items-center justify-between px-8 sticky top-0 z-50">
        <div className="flex items-center space-x-6">
          <div className="flex flex-col">
            <h1 className="text-xl font-display font-bold tracking-widest text-white flex items-center">
              <Shield className="w-5 h-5 mr-2 text-forensic-accent" />
              CHRONATRACE <span className="text-[10px] ml-2 text-forensic-muted opacity-50 font-mono">v2.1.4-REASONING</span>
            </h1>
          </div>
          
          <nav className="flex space-x-1 ml-8">
            {[
              { id: 'intelligence', label: 'Intelligence HUD', icon: Cpu },
              { id: 'locker', label: 'Evidence Locker', icon: Database },
              { id: 'timeline', label: 'Timeline Alignment', icon: Activity },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`flex items-center px-4 py-1.5 rounded text-[10px] font-mono uppercase tracking-widest transition-all ${
                  activeTab === tab.id 
                    ? 'bg-forensic-accent/10 text-forensic-accent border border-forensic-accent/30' 
                    : 'text-forensic-muted hover:text-white'
                }`}
              >
                <tab.icon className="w-3 h-3 mr-2" />
                {tab.label}
              </button>
            ))}
          </nav>
        </div>

        <div className="flex items-center space-x-6">
           <div className="flex items-center space-x-2">
              <div className="w-2 h-2 rounded-full bg-forensic-safe animate-pulse" />
              <span className="text-[10px] font-mono text-forensic-muted uppercase">Intelligence Core: Online</span>
           </div>
           <div className="px-3 py-1 rounded bg-red-500/10 border border-red-500/30 flex items-center">
              <ShieldAlert className="w-3 h-3 mr-2 text-red-500" />
              <span className="text-[10px] font-mono text-red-400 uppercase">3 Conflicts Detected</span>
           </div>
        </div>
      </header>

      {/* Main Command Center Layout */}
      <div className="flex-1 grid grid-cols-12 gap-0">
        
        {/* Left Sidebar: Live Stream & Metrics */}
        <aside className="col-span-3 border-r border-forensic-border bg-forensic-surface/30 p-6 space-y-8 overflow-y-auto">
          <div className="space-y-4">
            <h3 className="text-[10px] font-mono text-forensic-muted uppercase tracking-[0.2em]">Quick Ingestion</h3>
            <UploadZone />
          </div>

          <div className="space-y-4 pt-8 border-t border-forensic-border">
            <h3 className="text-[10px] font-mono text-forensic-muted uppercase tracking-[0.2em]">Forensic Health</h3>
            <div className="space-y-3">
              {[
                { label: 'OCR Engine', status: 'Optimal', val: 98 },
                { label: 'LLM Reasoning', status: 'Meta-Llama-3', val: 100 },
                { label: 'CCTV Pipeline', status: 'YOLOv8n', val: 72 },
              ].map((m, i) => (
                <div key={i} className="space-y-1">
                  <div className="flex justify-between text-[9px] font-mono uppercase">
                    <span className="text-white">{m.label}</span>
                    <span className="text-forensic-muted">{m.status}</span>
                  </div>
                  <div className="h-1 bg-forensic-border rounded-full overflow-hidden">
                    <div className="h-full bg-forensic-accent/40" style={{ width: `${m.val}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>
          
          <div className="pt-8 border-t border-forensic-border">
             <h3 className="text-[10px] font-mono text-forensic-muted uppercase tracking-[0.2em] mb-4">Conflict Stream</h3>
             <ContradictionPanel />
          </div>
        </aside>

        {/* Center/Right: Intelligence & Data */}
        <div className="col-span-9 bg-forensic-bg relative overflow-y-auto">
          <div className="p-8 max-w-5xl mx-auto space-y-12">
            
            {activeTab === 'intelligence' && (
              <motion.div 
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="space-y-12"
              >
                <section>
                  <div className="flex items-center justify-between mb-8">
                    <h2 className="text-2xl font-display font-bold">Investigative Intelligence</h2>
                    <span className="px-3 py-1 rounded-full border border-forensic-border text-[10px] font-mono text-forensic-muted">
                      Last Synthesized: 2m ago
                    </span>
                  </div>
                  <ScenarioDashboard />
                </section>
              </motion.div>
            )}

            {activeTab === 'locker' && (
              <motion.div 
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <div className="flex items-center justify-between mb-8">
                  <h2 className="text-2xl font-display font-bold">Evidence Locker</h2>
                  <div className="flex space-x-2">
                     <button className="px-3 py-1.5 bg-forensic-surface border border-forensic-border rounded text-[10px] font-mono uppercase">Filter: High Priority</button>
                  </div>
                </div>
                <EvidenceList />
              </motion.div>
            )}

            {activeTab === 'timeline' && (
              <motion.div 
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <h2 className="text-2xl font-display font-bold mb-8">Forensic Timeline Reconstruction</h2>
                <TimelineView />
              </motion.div>
            )}

          </div>
        </div>
      </div>

      {/* Floating Assistant Widget */}
      <InvestigativeAssistant />
      
      {/* HUD Background Effects */}
      <div className="fixed inset-0 pointer-events-none opacity-[0.03] scanline z-[100]" />
    </main>
  );
}
