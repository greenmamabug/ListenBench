import { useState } from 'react';
import { Link, useNavigate } from 'react-router';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { ArrowRight, Check, Headphones, Library, Search, Settings2, Upload, Waves } from 'lucide-react';
import { getSettings, updateSettings } from '../api/settings';
import { searchPodcasts } from '../api/podcastSearch';
import { addFeed } from '../api/feeds';
import { getErrorMessage } from '../api/client';
import ListenNotesBrowser from '../components/ListenNotesBrowser';

export default function ListenBench() {
  const navigate = useNavigate();
  const cache = useQueryClient();
  const settings = useQuery({ queryKey: ['settings'], queryFn: getSettings });
  const [key, setKey] = useState('');
  const [query, setQuery] = useState('');
  const [submitted, setSubmitted] = useState('');
  const [showSetup, setShowSetup] = useState(false);
  const connected = settings.data?.listenNotesApiKeyConfigured;
  const selected = settings.data?.podcastSearchProvider?.value === 'listennotes';
  const connect = useMutation({
    mutationFn: () => updateSettings({ podcastSearchProvider: 'listennotes', ...(key.trim() ? { listenNotesApiKey: key.trim() } : {}) }),
    onSuccess: async () => { setKey(''); await cache.invalidateQueries({ queryKey: ['settings'] }); setShowSetup(false); },
  });
  const results = useQuery({ queryKey: ['listenbench-discovery', submitted], queryFn: () => searchPodcasts(submitted), enabled: !!submitted && !!connected && selected, retry: false });
  const subscribe = useMutation({ mutationFn: (url: string) => addFeed(url), onSuccess: async (feed) => { await cache.invalidateQueries({ queryKey: ['feeds'] }); navigate(`/feeds/${feed.slug}`); } });

  return <div className="lb-home max-w-7xl mx-auto px-4 sm:px-6 py-8 sm:py-12">
    <div className="flex flex-wrap justify-between items-center gap-3 mb-8">
      <p className="text-sm font-medium text-muted-foreground">Your personal listening studio</p>
      <span className="lb-status"><span className="h-2 w-2 rounded-full bg-emerald-500" /> Local workspace · audio stays on this computer</span>
    </div>
    <section className="lb-hero">
      <div className="relative z-10 max-w-2xl">
        <p className="text-xs font-bold tracking-[0.22em] uppercase text-teal-700 mb-5">A little less noise. A lot more listening.</p>
        <h1 className="text-4xl sm:text-6xl font-semibold tracking-tight leading-[1.08] text-slate-900">Make room for<br /><span className="text-teal-700">the good parts.</span></h1>
        <p className="text-base sm:text-lg leading-relaxed text-slate-600 max-w-lg mt-6">Find a podcast, bring it into your library, and prepare your next listen. Your originals stay safe while you review and edit.</p>
        <div className="flex flex-wrap gap-3 mt-8">
          <a href="#discover" className="lb-primary"><Search size={18} /> Find a podcast <ArrowRight size={17} /></a>
          <Link to="/add" className="lb-secondary"><Upload size={18} /> Import audio</Link>
        </div>
      </div>
      <div className="lb-wave" aria-hidden="true">{Array.from({ length: 27 }, (_, i) => <span key={i} style={{ height: `${24 + Math.sin(i * 0.83) ** 2 * 145}px` }} />)}</div>
      <div className="relative z-10 mt-10 flex flex-wrap gap-5 text-xs text-slate-600"><span>✓ Original audio preserved</span><span>✓ Review before exporting</span><span>✓ Powered by MinusPod audio tools</span></div>
    </section>
    <div className="grid sm:grid-cols-3 gap-4 my-6">
      {[{ Icon: Library, title: 'Your library', text: 'Podcasts, episodes, and your saved audio.', to: '/library', color: 'bg-teal-50 text-teal-700' }, { Icon: Waves, title: 'Processing queue', text: 'Follow downloads and audio processing.', to: '/queue', color: 'bg-violet-50 text-violet-700' }, { Icon: Settings2, title: 'Make it yours', text: 'Transcription, ad removal, and output settings.', to: '/settings', color: 'bg-orange-50 text-orange-700' }].map(({ Icon, title, text, to, color }) => <Link key={to} to={to} className="lb-shortcut group"><span className={`p-3 rounded-2xl ${color}`}><Icon size={21} /></span><div className="flex-1"><h2 className="font-semibold">{title}</h2><p className="text-xs text-muted-foreground mt-1 leading-relaxed">{text}</p></div><ArrowRight size={17} className="text-muted-foreground group-hover:translate-x-1 transition-transform" /></Link>)}
    </div>
    <section id="discover" className="lb-panel scroll-mt-24">
      <ListenNotesBrowser />
      <details><summary className="cursor-pointer text-sm font-semibold py-3 text-muted-foreground">Optional: search using a Listen Notes API key</summary>
      <div className="flex flex-wrap items-start justify-between gap-4 mb-6"><div><p className="text-xs font-bold uppercase tracking-widest text-teal-700 mb-2">Discover</p><h2 className="text-2xl font-semibold tracking-tight">Your next great listen</h2><p className="text-sm text-muted-foreground mt-2">Search Listen Notes and add podcasts directly to your library.</p></div><button className="lb-secondary" onClick={() => setShowSetup(!showSetup)}><Headphones size={17} /> {connected && selected ? 'Listen Notes connected' : 'Connect Listen Notes'}</button></div>
      {(showSetup || !connected || !selected) && <form className="lb-connect" onSubmit={e => { e.preventDefault(); connect.mutate(); }}>
        <div><h3 className="font-semibold">Connect your podcast directory</h3><p className="text-sm text-muted-foreground mt-1">Use a Listen Notes API key, not your account password. <a className="underline text-teal-700" href="https://www.listennotes.com/api/" target="_blank" rel="noreferrer">Get your API key</a>. It is stored by your local app.</p></div>
        <div className="flex flex-col sm:flex-row gap-3 mt-4"><input className="lb-input flex-1" type="password" aria-label="Listen Notes API key" placeholder={connected ? 'Key saved — enter a replacement if needed' : 'Paste your Listen Notes API key'} value={key} onChange={e => setKey(e.target.value)} autoComplete="off" /><button className="lb-primary" disabled={connect.isPending || (!connected && !key.trim())}>{connect.isPending ? 'Saving…' : connected ? 'Use Listen Notes' : 'Save & connect'}</button></div>
        {connect.isError && <p role="alert" className="text-red-700 text-sm mt-3">{getErrorMessage(connect.error)}</p>}
      </form>}
      <form onSubmit={e => { e.preventDefault(); if (query.trim()) setSubmitted(query.trim()); }} className="flex flex-col sm:flex-row gap-3 mt-5"><label className="relative flex-1"><Search size={20} className="absolute top-4 left-4 text-muted-foreground" /><input className="lb-input w-full pl-12" aria-label="Search Listen Notes" placeholder="Search a show, topic, or creator…" value={query} onChange={e => setQuery(e.target.value)} /></label><button className="lb-primary" disabled={!connected || !selected || !query.trim() || results.isFetching}>{results.isFetching ? 'Searching…' : 'Search podcasts'}</button></form>
      {results.isError && <p role="alert" className="text-red-700 mt-4">{getErrorMessage(results.error)}</p>}
      {subscribe.isError && <p role="alert" className="text-red-700 mt-4">{getErrorMessage(subscribe.error)}</p>}
      {results.data && <div className="grid sm:grid-cols-2 gap-4 mt-6">{results.data.length === 0 && <p>No podcasts found. Try another name or topic.</p>}{results.data.map(item => <article key={item.feedUrl || item.id} className="flex gap-4 p-4 rounded-2xl border border-border"><img src={item.artworkUrl} alt="" className="w-20 h-20 rounded-xl object-cover bg-muted" /><div className="min-w-0 flex-1"><h3 className="font-semibold">{item.title}</h3><p className="text-xs text-muted-foreground mt-1">{item.author}</p><button disabled={subscribe.isPending || !item.feedUrl} className="lb-secondary mt-3 text-xs" onClick={() => subscribe.mutate(item.feedUrl)}><Check size={14} /> {subscribe.isPending ? 'Adding…' : 'Add to library'}</button></div></article>)}</div>}
      {!submitted && <div className="text-center py-10 mt-4 rounded-2xl bg-muted/40"><Headphones size={30} className="mx-auto text-teal-600 mb-3" /><p className="font-medium">Start with something you love.</p><p className="text-sm text-muted-foreground mt-1">Search above, or import an RSS feed or audio file.</p><Link to="/add" className="inline-block text-sm text-teal-700 font-semibold mt-4">Import from another source →</Link></div>}
      </details>
    </section>
  </div>;
}
