import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router';
import { ExternalLink, Plus } from 'lucide-react';
import { apiRequest, getErrorMessage } from '../api/client';
import { addFeed } from '../api/feeds';

interface BrowserState {
  status: string;
  error: string | null;
  selection: { title: string; url: string; feeds: string[] } | null;
}

export default function ListenNotesBrowser() {
  const navigate = useNavigate();
  const cache = useQueryClient();
  const browser = useQuery({ queryKey: ['listennotes-browser'], queryFn: () => apiRequest<BrowserState>('/listennotes/browser'), refetchInterval: 2500, retry: false });
  const open = useMutation({ mutationFn: () => apiRequest<BrowserState>('/listennotes/browser', { method: 'POST' }), onSuccess: () => cache.invalidateQueries({ queryKey: ['listennotes-browser'] }) });
  const add = useMutation({ mutationFn: (url: string) => addFeed(url), onSuccess: async feed => { await cache.invalidateQueries({ queryKey: ['feeds'] }); navigate(`/feeds/${feed.slug}`); } });
  const selection = browser.data?.selection;
  const active = browser.data?.status === 'open' || browser.data?.status === 'opening';
  return <section className="lb-connect mb-6">
    <div className="flex flex-wrap items-start justify-between gap-4">
      <div className="max-w-xl"><h3 className="text-xl font-semibold">Use your Listen Notes account</h3><p className="text-sm text-muted-foreground mt-2">Sign in directly in a browser window. Find a podcast and click the green “Send podcast to ListenBench” button on its page. No API key needed.</p></div>
      <button className="lb-primary" onClick={() => open.mutate()} disabled={open.isPending || active}><ExternalLink size={17} /> {active ? 'Browser open — sign in there' : 'Open Listen Notes & sign in'}</button>
    </div>
    <p className="text-xs text-muted-foreground mt-3">Your login stays in a separate browser profile on this computer. Close the browser window when finished. For an episode, open its podcast page to import the show and choose the episode in your library.</p>
    {(open.isError || browser.isError || browser.data?.error || add.isError) && <p role="alert" className="text-sm text-red-700 mt-4">{browser.data?.error || getErrorMessage(open.error || browser.error || add.error)}</p>}
    {selection && <div className="mt-5 p-5 rounded-2xl bg-card border border-border"><h4 className="font-semibold">{selection.title}</h4><p className="text-xs text-muted-foreground break-all mt-1">{selection.url}</p>{selection.feeds.length ? <div className="space-y-3 mt-4">{selection.feeds.map(url => <div key={url} className="flex flex-wrap justify-between items-center gap-3"><p className="text-sm break-all flex-1">{url}</p><button className="lb-primary" disabled={add.isPending} onClick={() => add.mutate(url)}><Plus size={16} />{add.isPending ? 'Importing…' : 'Import podcast'}</button></div>)}</div> : <p className="text-sm mt-3">This page did not expose an RSS link. Open the podcast’s main page or its RSS link, then send it again. Nothing has been imported.</p>}</div>}
  </section>;
}
