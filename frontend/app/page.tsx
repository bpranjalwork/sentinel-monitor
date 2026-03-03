/* eslint-disable react-hooks/set-state-in-effect */
"use client";
import { useEffect, useState } from "react";
import axios from "axios";

interface Monitor {
  id: number;
  name: string;
  url: string;
  last_status: number | null;
}

export default function Home() {
  const [monitors, setMonitors] = useState<Monitor[]>([]);
  const [newName, setNewName] = useState("");
  const [newUrl, setNewUrl] = useState("");

  // CONSOLIDATED: Only one version of fetchData
  const fetchData = async () => {
    try {
      // Use the timestamp to prevent caching issues
      const res = await axios.get(`http://127.0.0.1:8000/monitors?t=${new Date().getTime()}`);
      console.log("Data received:", res.data);
      setMonitors(res.data);
    } catch (err) {
      console.error("System Error: API Unreachable", err);
    }
  };

  const addMonitor = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await axios.post("http://127.0.0.1:8000/monitors", {
        name: newName,
        url: newUrl,
      });
      setNewName("");
      setNewUrl("");
      fetchData(); // Triggers the unified fetchData
    } catch (err) {
      alert("Failed to add monitor.");
    }
  };

  const deleteMonitor = async (id: number) => {
    try {
      await axios.delete(`http://127.0.0.1:8000/monitors/${id}`);
      fetchData(); 
    } catch (err) {
      console.error("Delete failed", err);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-[#0f172a] text-slate-200 p-8 font-sans">
      <header className="max-w-6xl mx-auto mb-10 flex justify-between items-end border-b border-slate-700 pb-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">Sentinel Engine</h1>
          <p className="text-slate-400 text-sm mt-1">Infrastructure Monitoring Dashboard</p>
        </div>
      </header>

      <main className="max-w-6xl mx-auto">
        {/* Registration Form */}
        <section className="mb-12 bg-[#1e293b] p-6 rounded-lg border border-slate-700">
          <h2 className="text-sm font-bold uppercase tracking-widest text-slate-400 mb-4">Register New Target</h2>
          <form onSubmit={addMonitor} className="flex flex-wrap gap-4">
            <input 
              className="bg-[#0f172a] border border-slate-700 rounded p-2 flex-1 text-sm focus:outline-none focus:border-emerald-500"
              placeholder="Service Name"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              required
            />
            <input 
              className="bg-[#0f172a] border border-slate-700 rounded p-2 flex-1 text-sm focus:outline-none focus:border-emerald-500"
              placeholder="URL"
              value={newUrl}
              onChange={(e) => setNewUrl(e.target.value)}
              required
            />
            <button type="submit" className="bg-emerald-600 hover:bg-emerald-500 text-white font-bold py-2 px-6 rounded transition-colors text-sm">
              DEPLOY MONITOR
            </button>
          </form>
        </section>

        {/* Grid Display */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {monitors.map((m) => (
            <div key={m.id} className="bg-[#1e293b] border border-slate-700 rounded-lg p-5 flex flex-col justify-between">
              <div>
                <div className="flex justify-between items-start mb-4">
                  <h2 className="font-semibold text-lg text-white truncate">{m.name}</h2>
                  <span className={`px-2 py-1 rounded text-[10px] font-bold ${
                    m.last_status === 200 ? "bg-emerald-500/10 text-emerald-400" : "bg-rose-500/10 text-rose-400"
                  }`}>
                    {m.last_status === 200 ? "ONLINE" : m.last_status === null ? "PENDING" : "OFFLINE"}
                  </span>
                </div>
                <code className="text-[10px] text-slate-500 block mb-6 truncate">{m.url}</code>
              </div>

              <div className="pt-4 border-t border-slate-700/50">
                <div className="flex justify-between items-center mb-4">
                  <span className="text-2xl font-mono text-white">{m.last_status || "--"}</span>
                  <span className="text-[10px] text-slate-500 uppercase tracking-wider">Response Code</span>
                </div>
                
                <button 
                  onClick={() => deleteMonitor(m.id)}
                  className="w-full border border-rose-500/40 text-rose-400 text-[10px] py-2 rounded hover:bg-rose-600 hover:text-white transition-all uppercase font-bold tracking-widest"
                >
                  Terminate Monitor
                </button>
              </div>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}