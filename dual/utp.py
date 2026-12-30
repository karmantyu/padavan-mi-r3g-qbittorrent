"""Apply after the pinned USB Test 2 port, inside the upstream tree."""
from pathlib import Path
src=Path('crates/librqbit/src/listen.rs')
anchor='let mut utp_opts = self.utp_opts.take().unwrap_or_default();'
code=src.read_text()
assert code.count(anchor)==1
src.write_text(code.replace(anchor,anchor+'''
        // Per-stream limits for memory-constrained routers. Keep 32 KiB initial TX.
        fn padavan_limit(key: &str) -> Option<std::num::NonZeroUsize> {
            let kib = std::env::var(key).ok().and_then(|v| v.parse::<usize>().ok())
                .filter(|n| matches!(*n, 64|128|256|512|1024)).unwrap_or(256);
            std::num::NonZeroUsize::new(kib * 1024)
        }
        utp_opts.vsock_rx_bufsize_bytes = padavan_limit("RQBIT_UTP_RX_KIB");
        utp_opts.vsock_tx_bufsize_bytes_max = padavan_limit("RQBIT_UTP_TX_KIB");
        if self.mode.utp_enabled() {
            tracing::info!("uTP limits KiB RX={} TX={}",
                utp_opts.vsock_rx_bufsize_bytes.unwrap().get()/1024,
                utp_opts.vsock_tx_bufsize_bytes_max.unwrap().get()/1024);
        }'''))
sock=Path('librqbit-utp-0.7.0/src/socket.rs')
code=sock.read_text()
anchor='try_set_udp_rcvbuf(sock.socket(), so_recvbuf);'
assert code.count(anchor)==1
sock.write_text(code.replace(anchor,'try_set_udp_rcvbuf(sock.socket(), so_recvbuf.min(1024 * 1024));'))
