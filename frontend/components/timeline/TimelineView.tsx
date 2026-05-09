'use client';

import { useEffect, useState } from 'react';
import api from '@/lib/api';
import { Clock, Activity, Video, MapPin, Tag } from 'lucide-react';
import { motion } from 'framer-motion';

export default function TimelineView() {
  const [events, setEvents] = useState<any[]>([]);

  const fetchTimeline = async () => {
    try {
      const response = await api.get('/timeline');
      setEvents(response.data);
    } catch (error) {
      console.error('Failed to fetch timeline', error);
    }
  };

  const generateTimeline = async () => {
    try {
      await api.post('/timeline/generate');
      fetchTimeline();
    } catch (error) {
      console.error('Failed to generate timeline', error);
    }
  };

  useEffect(() => {
    fetchTimeline();
  }, []);

  const getSourceColor = (source: string) => {
    if (source.includes('cctv')) return 'bg-yellow-500/20 border-yellow-500/30 text-yellow-400';
    if (source.includes('system')) return 'bg-gray-500/20 border-gray-500/30 text-gray-400';
    return 'bg-blue-500/20 border-blue-500/30 text-blue-400';
  };

  const getSourceIcon = (source: string) => {
    if (source.includes('cctv')) return <Video className="w-4 h-4 text-yellow-400" />;
    if (source.includes('system')) return <Activity className="w-4 h-4 text-gray-400" />;
    return <Tag className="w-4 h-4 text-blue-400" />;
  };

  return (
    <div className="mt-12 w-full">
      <div className="flex items-center justify-between mb-8 border-b border-forensic-border pb-4">
        <div>
          <h2 className="text-xl font-display text-white">Reconstructed Chronology</h2>
          <p className="text-sm text-forensic-muted font-mono">Aggregated Temporal Evidence</p>
        </div>
        <button 
          onClick={generateTimeline}
          className="px-4 py-2 bg-forensic-accent/20 hover:bg-forensic-accent/40 text-forensic-accent border border-forensic-accent/50 rounded transition-colors font-mono text-xs uppercase tracking-widest"
        >
          Rebuild Timeline
        </button>
      </div>

      <div className="space-y-6 relative before:absolute before:inset-0 before:ml-5 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-forensic-border before:to-transparent">
        {events.length === 0 ? (
          <div className="text-center text-forensic-muted font-mono py-10">No temporal events extracted yet.</div>
        ) : (
          events.map((event, idx) => (
            <motion.div 
              key={event.id}
              initial={{ opacity: 0, x: idx % 2 === 0 ? -20 : 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: idx * 0.05 }}
              className={`relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active`}
            >
              <div className={`flex items-center justify-center w-10 h-10 rounded-full border-2 border-forensic-bg bg-forensic-surface shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2 shadow shadow-forensic-accent/20 relative z-10`}>
                {getSourceIcon(event.source)}
              </div>
              
              <div className="w-[calc(100%-4rem)] md:w-[calc(50%-2.5rem)] p-4 rounded border border-forensic-border bg-forensic-surface/80 backdrop-blur">
                <div className="flex items-center justify-between mb-2">
                  <time className="font-mono text-xs text-forensic-accent flex items-center">
                    <Clock className="w-3 h-3 mr-1" />
                    {new Date(event.timestamp).toLocaleString()}
                  </time>
                  <span className={`text-[9px] uppercase tracking-wider font-bold px-2 py-0.5 rounded border ${getSourceColor(event.source)}`}>
                    {event.source.replace('_', ' ')}
                  </span>
                </div>
                <p className="text-sm text-white font-medium mb-2 leading-relaxed">
                  {event.event_description}
                </p>
                <div className="flex items-center justify-between mt-3 pt-3 border-t border-forensic-border/50 text-[10px] text-forensic-muted font-mono">
                  <span title="Evidence ID">Ev: {event.evidence_id.substring(0,8)}</span>
                  <span title="Confidence">{(event.confidence * 100).toFixed(1)}%</span>
                </div>
              </div>
            </motion.div>
          ))
        )}
      </div>
    </div>
  );
}
