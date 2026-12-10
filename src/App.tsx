import { registerPlugin } from '@capacitor/core';
import { useCallback, useEffect, useState } from 'react';
import { keyAfterTranspose, semitonesToKey, transposeContent } from './domain/music/transposer';

type Page = 'home' | 'library' | 'sets' | 'setlist' | 'stage' | 'admin' | 'session';
type Setlist = { id: string; name: string; itemCount?: number };
type Song = { id: string; title: string; artist?: string; originalKey?: string; pageCount: number; itemId?: string };
type SongPage = { pageNumber: number; pageTotal: number; content: string };
type CatalogSummary = { songsCount: number; setlistsCount: number; recentSetlists: Setlist[] };
type Result<T> = { items: T[]; hasMore?: boolean };
type SongDetails = { id: string; title: string; artist: string; originalKey: string; pages: SongPage[] };
type CatalogStoragePlugin = {
  getSummary(): Promise<CatalogSummary>;
  searchSongs(options: { query: string; limit: number; offset: number }): Promise<Result<Song>>;
  getSetlists(): Promise<Result<Setlist>>;
  getSetlistItems(options: { setlistId: string }): Promise<Result<Song>>;
  getSong(options: { songId: string }): Promise<SongDetails>;
  getSavedTone(options: { songId: string; setlistId?: string }): Promise<{ semitones: number }>;
  saveSongTone(options: { adminToken: string; songId: string; semitones: number }): Promise<void>;
  saveSetlistTone(options: { adminToken: string; setlistId: string; songId: string; semitones: number }): Promise<void>;
  configureAdmin(options: { pin: string }): Promise<{ token: string }>;
  authorizeAdmin(options: { pin: string }): Promise<{ token: string }>;
  revokeAdmin(): Promise<void>;
  getAdminStatus(): Promise<{ configured: boolean }>;
  changeAdminPin(options: { adminToken: string; pin: string }): Promise<{ token: string }>;
};
const CatalogStorage = registerPlugin<CatalogStoragePlugin>('CatalogStorage');

const navigation: { id: Exclude<Page, 'session' | 'setlist'>; label: string; icon: string }[] = [
  { id: 'home', label: 'Início', icon: '⌂' }, { id: 'library', label: 'Cifras', icon: '▤' },
  { id: 'sets', label: 'Sets', icon: '☷' }, { id: 'stage', label: 'Palco', icon: '◉' }, { id: 'admin', label: 'ADM', icon: '⚙' },
];

function App() {
  const [page, setPage] = useState<Page>('home');
  const [query, setQuery] = useState('');
  const [libraryQuery, setLibraryQuery] = useState('');
  const [catalog, setCatalog] = useState<CatalogSummary | null>(null);
  const [songs, setSongs] = useState<Song[]>([]);
  const [songOffset, setSongOffset] = useState(0);
  const [hasMore, setHasMore] = useState(false);
  const [setlists, setSetlists] = useState<Setlist[]>([]);
  const [activeSetlist, setActiveSetlist] = useState<Setlist | null>(null);
  const [setlistSongs, setSetlistSongs] = useState<Song[]>([]);
  const [activeIndex, setActiveIndex] = useState(0);
  const [song, setSong] = useState<SongDetails | null>(null);
  const [pageNumber, setPageNumber] = useState(1);
  const [toneOffset, setToneOffset] = useState(0);
  const [showKeyPicker, setShowKeyPicker] = useState(false);
  const [adminMode, setAdminMode] = useState(false);
  const [adminToken, setAdminToken] = useState('');
  const [toneSavedOffset, setToneSavedOffset] = useState(0);
  const [showToneSave, setShowToneSave] = useState(false);
  const [showAdminPin, setShowAdminPin] = useState(false);
  const [adminPin, setAdminPin] = useState('');
  const [adminPinSetup, setAdminPinSetup] = useState(false);
  const [changingPin, setChangingPin] = useState(false);
  const [error, setError] = useState('');
  const [searchError, setSearchError] = useState('');

  const loadCatalog = useCallback(() => CatalogStorage.getSummary().then(setCatalog).catch(() => setError('Banco local indisponível.')), []);
  useEffect(() => { void loadCatalog(); }, [loadCatalog]);
  useEffect(() => { if (page !== 'library') return; let live = true; setSongOffset(0); CatalogStorage.searchSongs({ query: libraryQuery, limit: 50, offset: 0 }).then(r => { if (live) { setSearchError(''); setSongs(r.items); setHasMore(Boolean(r.hasMore)); } }).catch((reason: unknown) => { if (live) { setSongs([]); setSearchError(reason instanceof Error ? reason.message : 'Falha ao pesquisar no SQLite local.'); } }); return () => { live = false; }; }, [libraryQuery, page]);
  useEffect(() => { if (page !== 'sets') return; CatalogStorage.getSetlists().then(r => setSetlists(r.items)).catch(() => setError('Falha ao consultar repertórios.')); }, [page]);
  useEffect(() => {
    if (page !== 'stage' || !setlistSongs[activeIndex]) return;
    let live = true; const current = setlistSongs[activeIndex]; setSong(null); setPageNumber(1);
    CatalogStorage.getSavedTone({songId:current.id,...(activeSetlist?{setlistId:activeSetlist.id}:{})}).then(t=>{if(live){setToneOffset(t.semitones);setToneSavedOffset(t.semitones);}}).catch(()=>setError('Falha ao carregar tonalidade local.'));
    CatalogStorage.getSong({ songId: current.id }).then(s => { if (live) setSong(s); }).catch(() => setError('Não foi possível abrir esta cifra.'));
    return () => { live = false; };
  }, [page, setlistSongs, activeIndex, activeSetlist]);

  useEffect(() => { if(page!=='admin')return;CatalogStorage.getAdminStatus().then(s=>setAdminPinSetup(!s.configured)).catch(()=>setError('Falha ao verificar o acesso ADM local.')); },[page]);
  const openLibrarySearch = () => { setLibraryQuery(query); setPage('library'); };
  async function openSetlist(set: Setlist) { setActiveSetlist(set); setPage('setlist'); try { const r = await CatalogStorage.getSetlistItems({ setlistId: set.id }); setSetlistSongs(r.items); } catch { setError('Falha ao carregar as músicas do repertório.'); } }
  function startSong(target: Song) { setActiveSetlist(null); setSetlistSongs([target]); setActiveIndex(0); setPage('stage'); }
  function startFromSet(index: number) { setActiveIndex(index); setPage('stage'); }
  function changeTone(delta: number) { setToneOffset(v => v + delta); }
  function chooseTone(key: string) { if (!song?.originalKey) return; const value = semitonesToKey(song.originalKey, key); if (value !== null) setToneOffset(value); setShowKeyPicker(false); }
  async function persistTone(scope: 'song'|'setlist', value=toneOffset) { const current=setlistSongs[activeIndex]; if(!adminMode||!adminToken||!current) return; try { if(scope==='song') await CatalogStorage.saveSongTone({adminToken,songId:current.id,semitones:value}); else if(activeSetlist) await CatalogStorage.saveSetlistTone({adminToken,setlistId:activeSetlist.id,songId:current.id,semitones:value}); else return; setToneOffset(value);setToneSavedOffset(value);setShowToneSave(false); } catch { setError('A gravação foi recusada. Entre novamente no modo ADM.'); } }
  async function enterAdmin() { try { const auth=changingPin?await CatalogStorage.changeAdminPin({adminToken,pin:adminPin}):adminPinSetup?await CatalogStorage.configureAdmin({pin:adminPin}):await CatalogStorage.authorizeAdmin({pin:adminPin}); setAdminToken(auth.token);setAdminMode(true);setShowAdminPin(false);setAdminPin('');setChangingPin(false); } catch { setError(changingPin||adminPinSetup?'O PIN precisa ter de 6 a 12 dígitos.':'PIN incorreto; permissão administrativa não concedida.'); } }
  async function leaveAdmin() { await CatalogStorage.revokeAdmin().catch(()=>undefined);setAdminToken('');setAdminMode(false);setShowAdminPin(false); }
  async function loadMore() { const next = songOffset + 50; const r = await CatalogStorage.searchSongs({ query: libraryQuery, limit: 50, offset: next }); setSongs(current => [...current, ...r.items]); setSongOffset(next); setHasMore(Boolean(r.hasMore)); }
  const activePage = page === 'session' ? 'stage' : (page === 'setlist' ? 'sets' : page);
  const currentEntry = setlistSongs[activeIndex];
  const currentPage = song?.pages.find(p => p.pageNumber === pageNumber);
  const visibleKey = keyAfterTranspose(song?.originalKey || null, toneOffset);
  const keyOptions = song?.originalKey ? Array.from({ length: 12 }, (_, offset) => keyAfterTranspose(song.originalKey, offset)).filter((key): key is string => Boolean(key)) : [];

  if (page === 'stage') return (
    <div className="app-shell stage-shell">
      <header className="stage-header">
        <button className="back-button" aria-label="Voltar" onClick={() => setPage(activeSetlist ? 'setlist' : 'library')}>‹</button>
        <div className="stage-title"><strong>{song?.title ?? currentEntry?.title ?? 'Carregando cifra…'}</strong><small>{activeSetlist?.name ?? song?.artist ?? 'Modo individual'}</small></div>
        <div className="tone-control" aria-label="Alterar tonalidade"><button aria-label="Baixar meio tom" onClick={() => changeTone(-1)}>−</button><button className="tone-current" disabled={!song?.originalKey} aria-label={song?.originalKey ? 'Selecionar tonalidade' : 'Tonalidade original não informada'} onClick={() => setShowKeyPicker(true)}>{visibleKey ?? (toneOffset === 0 ? 'ORIG' : `${toneOffset > 0 ? '+' : ''}${toneOffset}`)}</button><button aria-label="Subir meio tom" onClick={() => changeTone(1)}>+</button>{adminMode&&toneOffset!==toneSavedOffset&&<button className="tone-save" title="Salvar tonalidade" aria-label="Salvar tonalidade" onClick={()=>setShowToneSave(true)}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 3h13l4 4v14H3V3h1Zm2 0v6h11V3M7 21v-8h10v8"/></svg></button>}</div>
      </header>
      {showKeyPicker && song?.originalKey && <div className="key-picker-backdrop" onClick={() => setShowKeyPicker(false)}><section className="key-picker" role="dialog" aria-modal="true" aria-label="Selecionar tonalidade" onClick={e => e.stopPropagation()}><div className="section-heading"><h2>Tom da música</h2><button className="text-action" onClick={() => setShowKeyPicker(false)}>Fechar</button></div><div className="key-grid">{keyOptions.map(key => <button key={key} className={visibleKey === key ? 'selected' : ''} onClick={() => chooseTone(key)}>{key}</button>)}</div><button className="text-action align-start" onClick={()=>setToneOffset(0)}>Restaurar tonalidade original</button><p>Somente a tonalidade original cadastrada é usada como referência.</p></section></div>}
      {showToneSave&&<div className="key-picker-backdrop" onClick={()=>setShowToneSave(false)}><section className="key-picker" role="dialog" aria-modal="true" aria-label="Salvar tonalidade" onClick={e=>e.stopPropagation()}><div className="section-heading"><h2>Salvar como padrão</h2><button className="text-action" onClick={()=>setShowToneSave(false)}>Fechar</button></div><button className="button button-secondary" onClick={()=>void persistTone('song')}>Padrão desta música</button>{activeSetlist&&<button className="button button-secondary" onClick={()=>void persistTone('setlist')}>Somente {activeSetlist.name}</button>}<button className="text-action align-start" onClick={()=>void persistTone('song',0)}>Restaurar tonalidade original da música</button>{activeSetlist&&<button className="text-action align-start" onClick={()=>void persistTone('setlist',0)}>Restaurar original neste repertório</button>}</section></div>}
      {song && song.pages.length > 1 && <div className="page-switch"><button onClick={() => setPageNumber(n => Math.max(1, n - 1))} disabled={pageNumber <= 1}>‹ página</button><span>{pageNumber} / {song.pages.length}</span><button onClick={() => setPageNumber(n => Math.min(song.pages.length, n + 1))} disabled={pageNumber >= song.pages.length}>página ›</button></div>}
      <main className="stage-reading" aria-label="Cifra">
        {currentPage ? <pre>{transposeContent(currentPage.content.replace(/^\d+\/\d+[-–—]\s*[^\n]*\n?/, ''), toneOffset)}</pre> : <p className="loading-note">{error || 'Carregando conteúdo local…'}</p>}
      </main>
      <footer className="stage-footer"><button onClick={() => setActiveIndex(i => Math.max(0, i - 1))} disabled={activeIndex <= 0}>‹ Anterior</button><span>{activeIndex + 1} / {setlistSongs.length}</span><button onClick={() => setActiveIndex(i => Math.min(setlistSongs.length - 1, i + 1))} disabled={activeIndex >= setlistSongs.length - 1}>Próxima ›</button></footer>
    </div>
  );

  return <div className="app-shell">
    <header className="app-header"><div className="logo-mark" aria-hidden="true">~</div><div className="brand-copy"><div className="brand-name">NC<span>2</span></div><div className="brand-caption">LIVE MUSIC WORKSPACE</div></div><span className="header-glyph" aria-hidden="true">⌁</span><span className="local-status"><span aria-hidden="true" />LOCAL</span></header>
    <main className="page-content" key={page}>
      {page === 'home' && <>
        <section className="home-intro"><p className="eyebrow">SEU ESPAÇO MUSICAL</p><h1>Pronto para tocar?</h1></section>
        <section className="session-panel"><div className="session-label-row"><span className="eyebrow accent"><span className="live-dot" />SESSÃO DE PALCO</span><span className="wave-mark" aria-hidden="true">~ ~</span></div><h2>O palco é seu.</h2><p>Toque individualmente ou conecte toda a banda. Sem internet.</p><div className="button-pair"><button className="button button-primary" onClick={() => setPage('session')}>Criar sessão</button><button className="button button-secondary" onClick={() => setPage('session')}>Participar</button></div><button className="individual-link" onClick={() => setPage('library')}>Tocar individualmente <span aria-hidden="true">→</span></button></section>
        <section className="metric-grid"><button className="metric-card" onClick={() => setPage('library')}><span className="metric-icon">▤</span><strong className="metric-value">{catalog?.songsCount ?? '—'}</strong><span className="metric-title">Biblioteca</span><span className="metric-caption">Cifras neste aparelho</span></button><button className="metric-card" onClick={() => setPage('sets')}><span className="metric-icon">☷</span><strong className="metric-value">{catalog?.setlistsCount ?? '—'}</strong><span className="metric-title">Repertórios</span><span className="metric-caption">Setlists locais</span></button></section>
        <form className="home-search" role="search" onSubmit={e => { e.preventDefault(); openLibrarySearch(); }}><input aria-label="Buscar música ou artista" placeholder="Buscar música, artista ou letra" value={query} onChange={e => setQuery(e.target.value)} /><button aria-label="Buscar">⌕</button></form>
        <section className="recent-section"><div className="section-heading"><h2>Repertórios recentes</h2><button className="text-action" onClick={() => setPage('sets')}>Ver todos</button></div>{(catalog?.recentSetlists.length ?? 0) === 0 ? <p className="empty-inline">Abra um repertório para encontrá-lo aqui.</p> : catalog?.recentSetlists.map(s => <button className="recent-row" key={s.id} onClick={() => void openSetlist(s)}><span className="recent-icon">♫</span><span className="recent-copy"><strong>{s.name}</strong><small>Repertório local</small></span><span className="row-chevron">›</span></button>)}</section>
      </>}
      {page === 'library' && <section className="content-page"><p className="eyebrow">ACERVO MUSICAL</p><h1>Biblioteca</h1><label className="search-field"><span>⌕</span><input autoFocus aria-label="Buscar música, artista ou letra" placeholder="Buscar música, artista ou letra" value={libraryQuery} onChange={e => setLibraryQuery(e.target.value)} /></label><p className="result-count">{catalog?.songsCount ?? 0} cifras locais • {songs.length} exibidas</p>{searchError && <p role="alert" className="error-note">{searchError}</p>}<div className="song-list">{songs.map(s => <button className="song-row" key={s.id} onClick={() => startSong(s)}><span className="song-id">{s.id}</span><span className="song-copy"><strong>{s.title}</strong><small>{s.artist || `${s.pageCount} ${s.pageCount === 1 ? 'página' : 'páginas'}`}</small></span><span className="row-chevron">›</span></button>)}</div>{songs.length === 0 && !searchError && <EmptyState title={libraryQuery ? 'Nenhuma cifra encontrada' : 'Carregando biblioteca'} detail={libraryQuery ? 'Tente buscar por título, artista ou trecho da letra.' : 'Consultando o acervo local.'} />}{hasMore && <button className="button button-secondary" onClick={() => void loadMore()}>Carregar mais</button>}</section>}
      {page === 'sets' && <section className="content-page"><p className="eyebrow">ORGANIZAÇÃO DE SHOWS</p><h1>Repertórios</h1><p className="result-count">{setlists.length} repertórios locais</p><div className="song-list">{setlists.map(s => <button className="set-row" key={s.id} onClick={() => void openSetlist(s)}><span className="set-icon">☷</span><span className="song-copy"><strong>{s.name}</strong><small>{s.itemCount} músicas</small></span><span className="row-chevron">›</span></button>)}</div></section>}
      {page === 'setlist' && <section className="content-page"><button className="text-action align-start" onClick={() => setPage('sets')}>‹ Repertórios</button><p className="eyebrow">ORDEM ORIGINAL • {setlistSongs.length} ITENS</p><h1>{activeSetlist?.name}</h1><div className="song-list">{setlistSongs.map((s, i) => <button className="song-row" key={s.itemId ?? `${s.id}-${i}`} onClick={() => startFromSet(i)}><span className="song-id">{String(i + 1).padStart(2, '0')}</span><span className="song-copy"><strong>{s.title}</strong><small>ID {s.id} • {s.pageCount} {s.pageCount === 1 ? 'página' : 'páginas'}</small></span><span className="row-chevron">›</span></button>)}</div><button className="button button-primary" disabled={!setlistSongs.length} onClick={() => startFromSet(0)}>Iniciar repertório</button></section>}
      {page === 'session' && <section className="content-page state-page"><p className="eyebrow">SESSÃO LOCAL</p><h1>Sessão de palco</h1><EmptyState title="Sincronização ainda não implementada" detail="Criar e participar de sessões depende da implementação e validação da comunicação local." /><button className="button button-secondary" onClick={() => setPage('home')}>Voltar ao início</button></section>}
      {page === 'admin' && <section className="content-page state-page"><p className="eyebrow">GESTÃO DA BIBLIOTECA</p><h1>Administração</h1>{adminMode?<><p className="result-count">Modo ADM ativo neste uso do aplicativo.</p><button className="button button-secondary" onClick={()=>{setChangingPin(true);setShowAdminPin(true)}}>Alterar PIN ADM</button><button className="button button-secondary" onClick={()=>void leaveAdmin()}>Sair do modo ADM</button></>:<><p className="result-count">Permissão local necessária para persistir tonalidades. O PIN é validado pela camada SQLite nativa.</p><button className="button button-primary" onClick={()=>setShowAdminPin(true)}>{adminPinSetup?'Configurar PIN ADM':'Entrar no modo ADM'}</button></>}<EmptyState title="Gerenciamento da biblioteca pendente" detail="Cadastro e edição de cifras ainda não estão disponíveis." /></section>}
      {error && <p role="status" className="error-note">{error}</p>}
    </main>
    {showAdminPin&&<div className="key-picker-backdrop" onClick={()=>{setShowAdminPin(false);setChangingPin(false)}}><form className="key-picker" role="dialog" aria-modal="true" aria-label="Acesso administrativo" onSubmit={e=>{e.preventDefault();void enterAdmin()}} onClick={e=>e.stopPropagation()}><div className="section-heading"><h2>{changingPin?'Alterar PIN ADM':adminPinSetup?'Configurar PIN ADM':'Acesso ADM'}</h2><button type="button" className="text-action" onClick={()=>{setShowAdminPin(false);setChangingPin(false)}}>Fechar</button></div><input type="password" inputMode="numeric" minLength={6} maxLength={12} value={adminPin} onChange={e=>setAdminPin(e.target.value)} placeholder="PIN de 6 a 12 dígitos" aria-label="PIN administrativo" /><button className="button button-primary" type="submit">{changingPin?'Salvar novo PIN':adminPinSetup?'Salvar PIN':'Entrar'}</button></form></div>}
    <nav className="bottom-nav" aria-label="Navegação principal">{navigation.map(({ id,label,icon }) => <button className={activePage===id?'nav-item active':'nav-item'} key={id} onClick={() => setPage(id)} aria-current={activePage===id?'page':undefined}><span className="nav-icon">{icon}</span><span>{label}</span></button>)}</nav>
  </div>;
}
function EmptyState({ title, detail }: { title: string; detail: string }) { return <div className="empty-state"><span className="empty-mark">~</span><h2>{title}</h2><p>{detail}</p></div>; }
export default App;
