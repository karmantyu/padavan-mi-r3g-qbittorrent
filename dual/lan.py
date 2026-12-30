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
    let (network, bits) = cidr.split_once('/')?;
    let network = network.parse::<Ipv4Addr>().ok()?;
    let bits = bits.parse::<u32>().ok()?;
    if !(8..=32).contains(&bits) {return None;}
    let mask = u32::MAX << (32-bits);
    let peer = &request.extensions().get::<ConnectInfo<librqbit_dualstack_sockets::WrappedSocketAddr>>()?.0;
    let SocketAddr::V4(remote) = peer.0.to_string().parse::<SocketAddr>().ok()? else {return None};
    if !(remote.ip().is_private() && local.ip().is_private()
        || remote.ip().is_loopback() && local.ip().is_loopback())
        || (u32::from(*remote.ip()) & mask) != u32::from(network) {return None;}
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
