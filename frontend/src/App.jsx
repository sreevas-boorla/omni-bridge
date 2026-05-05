import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Dashboard from './components/Dashboard';
import SchemaMapper from './components/SchemaMapper';
import ValidationQueue from './components/ValidationQueue';
import ConflictLog from './components/ConflictLog';
import { checkHealth } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [health, setHealth] = useState(null);

  useEffect(() => {
    const fetchHealth = async () => {
      try {
        const res = await checkHealth();
        setHealth(res.data);
      } catch {
        setHealth(null);
      }
    };
    fetchHealth();
    const interval = setInterval(fetchHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return <Dashboard />;
      case 'mapper':
        return <SchemaMapper />;
      case 'validation':
        return <ValidationQueue />;
      case 'conflicts':
        return <ConflictLog />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="min-h-screen bg-bg-primary">
      {/* Background gradient orbs */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden z-0">
        <div
          className="absolute -top-40 -left-40 w-96 h-96 rounded-full opacity-20 blur-3xl"
          style={{ background: 'radial-gradient(circle, rgba(99,102,241,0.3), transparent 70%)' }}
        />
        <div
          className="absolute top-1/2 -right-40 w-96 h-96 rounded-full opacity-15 blur-3xl"
          style={{ background: 'radial-gradient(circle, rgba(16,185,129,0.3), transparent 70%)' }}
        />
        <div
          className="absolute -bottom-40 left-1/3 w-96 h-96 rounded-full opacity-10 blur-3xl"
          style={{ background: 'radial-gradient(circle, rgba(59,130,246,0.3), transparent 70%)' }}
        />
      </div>

      {/* Content */}
      <div className="relative z-10">
        <Navbar activeTab={activeTab} onTabChange={setActiveTab} health={health} />
        <main className="max-w-7xl mx-auto px-6 py-8">
          {renderContent()}
        </main>
      </div>
    </div>
  );
}
