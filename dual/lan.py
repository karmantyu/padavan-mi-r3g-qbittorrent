"""Private LAN exception for Padavan. Keep Basic authentication as the fallback."""
from pathlib import Path
src = Path('crates/librqbit/src')
def inject(file, anchor, code):
    p=src/file
    s=p.read_text()
    assert s.count(anchor)==1, file
    p.write_text(s.replace(anchor,anchor+code))

p=src/'http_api/mod.rs'
s=p.read_text()
anchor='async fn simple_basic_auth('
assert s.count(anchor)==1
s=s.replace(anchor,r'''// Never derive the caller from HTTP headers. Invalid or missing settings fail closed.
fn padavan_lan(request: &Request) -> Option<()> {
    use std::net::{Ipv4Addr, SocketAddrV4, SocketAddr};
    let policy = std::env::var("RQBIT_LAN_BYPASS").ok()?;
    let (host, cidr) = policy.split_once(',')?;
    let local = host.parse::<SocketAddrV4>().ok()?;
    let peer = &request.extensions().get::<ConnectInfo<librqbit_dualstack_sockets::WrappedSocketAddr>>()?.0;
    let SocketAddr::V4(remote) = peer.0.to_string().parse::<SocketAddr>().ok()? else {return None};
    if !(remote.ip().is_private() && local.ip().is_private()
        || remote.ip().is_loopback() && local.ip().is_loopback())
        {return None;}
    let mut matched = false;
    for subnet in cidr.split(',') {
        let (network, bits) = subnet.split_once('/')?;
        let network = network.parse::<Ipv4Addr>().ok()?;
        let bits = bits.parse::<u32>().ok()?;
        if !(8..=32).contains(&bits) {return None;}
        let mask = u32::MAX << (32-bits);
        matched |= (u32::from(*remote.ip()) & mask) == u32::from(network);
    }
    if !matched {return None;}
    let h = request.headers();
    if h.get("host")?.to_str().ok()? != host
        || h.contains_key("forwarded") || h.contains_key("x-forwarded-for")
        || h.contains_key("x-real-ip") {return None;}
    let origin = format!("http://{host}");
    if let Some(value) = h.get("origin") {
        if value.to_str().ok()? != origin {return None;}
    }
    if let Some(value) = h.get("referer") {
        if !value.to_str().ok()?.starts_with(&format!("{origin}/")) {return None;}
    }
    if let Some(value) = h.get("sec-fetch-site") {
        if !matches!(value.to_str().ok()?, "none"|"same-origin") {return None;}
    }
    Some(())
}

'''+anchor)
anchor='    let user_pass = headers'
assert s.count(anchor)==1
p.write_text(s.replace(anchor,'''    if padavan_lan(&request).is_some() {
        return Ok(next.run(request).await);
    }
'''+anchor))
inject('api.rs','AddTorrentResponse::Added(id, handle) => {','\n                eprintln!("PADAVAN torrent {} added", id);')
inject('torrent_state/live/mod.rs','if chunks.get_selected_pieces()[id.get_usize()] {','\n                eprintln!("PADAVAN torrent {} download completed", self.shared.id);')

# Wait for the final snapshot to pass through the existing serialized writer and fsync.
def edit(file,old,new,count=1):
    p=src/file
    s=p.read_text()
    assert s.count(old)==count,(file,old)
    p.write_text(s.replace(old,new))
f='bitv.rs'
inject(f,'pub trait BitV: Send + Sync {','''
    fn checkpoint(&self) -> Option<tokio::sync::oneshot::Receiver<()>> { None }
''')
inject(f,'struct DiskFlushRequest {','\n    ack: Option<tokio::sync::oneshot::Sender<()>>,')
edit(f,'snapshot: self.bv.clone(),','ack: None, snapshot: self.bv.clone(),',2)
inject(f,'pub struct DiskBackedBitV {','\n    closing: std::sync::atomic::AtomicBool,')
edit(f,'Ok(Self { bv, flush_tx: tx })','Ok(Self { bv, flush_tx: tx, closing: false.into() })')
inject(f,'impl Drop for DiskBackedBitV {\n    fn drop(&mut self) {','\n        if self.closing.load(std::sync::atomic::Ordering::Acquire) { return; }')
inject(f,'impl BitV for DiskBackedBitV {','''
    fn checkpoint(&self) -> Option<tokio::sync::oneshot::Receiver<()>> {
        let (tx,rx) = tokio::sync::oneshot::channel();
        self.closing.store(true,std::sync::atomic::Ordering::Release);
        let _ = self.flush_tx.send(DiskFlushRequest { snapshot:self.bv.clone(), ack:Some(tx) });
        Some(rx)
    }
''')
edit(f,'while let Ok(r) = rx.try_recv() {','while req.ack.is_none() {\n                        let Ok(r) = rx.try_recv() else { break; };')
inject(f,'tracing::error!(?filename, "error fsyncing bitv: {e:#}");\n                    }',' else if let Some(tx)=req.ack { let _=tx.send(()); }')
inject('session.rs','impl Session {', '''
    pub async fn padavan_stop(&self) -> anyhow::Result<()> {
        self.stop().await;
        let pending = self.with_torrents(|ts| ts.filter_map(|(_,t)|
            t.with_chunk_tracker(|ct|ct.get_have_pieces().checkpoint()).ok().flatten()
        ).collect::<Vec<_>>());
        let count=pending.len();
        let mut failed=0;
        for ack in pending {
            if ack.await.is_err() {failed+=1;}
        }
        anyhow::ensure!(failed==0,"Fast Resume checkpoint failed for {failed} torrents");
        eprintln!("PADAVAN Fast Resume snapshots synced: {count}");
        Ok(())
    }
''' ) if (src/'session.rs').read_text().count('impl Session {')==1 else None
assert 'padavan_stop' in (src/'session.rs').read_text()
m='../../rqbit/src/main.rs'
edit(m,'let http_api_fut = start_http_api(\n                    cancel,\n                    session.clone(),','let http_api_fut = start_http_api(\n                    cancel.clone(),\n                    session.clone(),')
edit(m,'                http_api_fut.await\n            }','''                let result = http_api_fut.await;
                if cancel.is_cancelled() { session.padavan_stop().await } else { result }
            }''')
edit(m,'std::thread::sleep(Duration::from_secs(5));','std::thread::sleep(Duration::from_secs(11));')
inject('session_stats/snapshot.rs','pub struct SessionStatsSnapshot {','''
    pub active_count: usize, pub completed_count: usize, pub seeding_count: usize,
    pub down_bps:u64, pub up_bps:u64,''')
inject('session_stats/snapshot.rs','            download_speed: s.down_speed_estimator.mbps().into(),','''
            active_count:0, completed_count:0, seeding_count:0,
            down_bps:(s.down_speed_estimator.mbps() as f64*1048576.) as u64,
            up_bps:(s.up_speed_estimator.mbps() as f64*1048576.) as u64,''')
edit('session_stats/mod.rs','SessionStatsSnapshot::from((&*self.stats, self.connector.stats().snapshot()))','''let mut snapshot=SessionStatsSnapshot::from((&*self.stats, self.connector.stats().snapshot()));
        let torrents=self.with_torrents(|ts|ts.map(|(_,t)|t.clone()).collect::<Vec<_>>());
        for t in torrents {
            let stats=t.stats();
            if stats.finished {snapshot.completed_count+=1;}
            if stats.live.is_some() {
                snapshot.active_count+=1;
                if stats.finished {snapshot.seeding_count+=1;}
            }
        }
        snapshot''')
