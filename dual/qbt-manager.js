(function ($) {
    var panel = $('#qbt_panel'), state = {};
    function request(op, value) {
        return $.ajax({type: 'POST', url: '/qbt.cgi', dataType: 'text',
            headers: {'X-Padavan-Qbt': '1'}, data: {op: op, value: value || ''}});
    }
    var storage = window.padavanStorage($, panel, 'qb', request, run, refresh, failed);
    function failed() { $('#qb_result').text('Request failed. Reload the page and check your administrator session.'); }
    function display(status) {
        state = status;
        var ready = status.rwfs && status.usb, running = !!status.running;
        var label = !status.rwfs ? 'Waiting for RWFS' : !status.usb ? 'Waiting for download drive' : running ? 'Running' : 'Stopped';
        $('#qb_status').text(status.version + ' — ' + label);
        $('#qb_auto').prop('checked', status.auto === '1');
        $('#qb_port').val(status.port);
        $('#qb_policy').text(status.policy === 'true' ? 'Login bypass: ' + status.nets : 'Password required');
        $('#qb_access').val(status.policy === 'true' ? 'edit' : 'off');
        $('#qb_nets').val(status.nets || '');
        $('#qb_open').toggle(running).attr('href', (status.https === 'true' ? 'https://' : 'http://') + location.hostname + ':' + status.port + '/');
        $('#qb_legacy').text(status.source ? 'Entware ' + (status.legacy || 'profile') + ', ' + status.size + ' KiB, ' + status.torrents +
            ' torrent files. Subnet bypass: ' + (status.oldpolicy === 'true' ? status.oldnets : 'off') : 'No Entware profile detected.');
        panel.find('button,input,select').prop('disabled', !!status.busy);
        function disable(op, test) { panel.find('[data-op="' + op + '"]').prop('disabled', !!status.busy || !!test); }
        storage(status, running || !!status.busy);
        $('#qb_storage').toggle(!status.rwfs);
        panel.find('[data-op="format"]').toggle(!!status.token);
        panel.find('[data-op="initvol"]').toggle(!!status.empty);
        disable('start', !ready || running); disable('stop', !running && !status.pending); disable('restart', !running || !ready);
        disable('import', !ready || !status.source); disable('remove', !status.imported || !status.legacy);
        disable('secret', !running); disable('recover', !ready || !status.profile); disable('access', !status.profile);
        $('#qb_watch').prop('checked', status.watch !== '0');
        $('#qb_memory').text((status.memory || 'Stopped') + ' | Restarts: ' + (status.restarts || '0'));
        $('#qb_last').text('Last unexpected exit: ' + (status.last || 'none since boot'));
        $('#qb_applied').text('Last preset: ' + (status.preset || 'custom') + '. Edit individual values in WebUI.');
        $('#qb_logging').text(status.logging === 'custom' ? 'Custom path. Viewer shows native logs only.' : 'Native logs (filtered)');
        $.each(['preset', 'nativelog', 'clearlogs'], function (_, op) { disable(op, running || status.pending || !status.profile); });
        disable('watch', !status.rwfs);
        $('#qb_result').text(status.result || '');
    }
    function refresh() {
        request('status').done(function (reply) {
            var s = {volumes: []};
            $.each(reply.split('\n'), function (_, line) {
                var i = line.indexOf('=');
                if (line.indexOf("volume=") === 0) { s.volumes.push(line.slice(7)); return; }
                if (i > 0) s[line.slice(0, i)] = line.slice(i + 1);
            });
            if (!s.version) { failed(); return; }
            display(s);
            if (s.busy) setTimeout(refresh, 1200);
        }).fail(failed);
    }
    // Update only the port and link when returning from the WebUI.
    $(window).bind('focus', function () {
        var previous = state;
        if (!previous.running || previous.busy) return;
        request('status').done(function (reply) {
            var match = /^port=([0-9]+)$/m.exec(reply);
            if (!match || previous !== state || !/^running=1$/m.test(reply) || /^busy=1$/m.test(reply)) return;
            var field = $('#qb_port');
            if (field.val() === previous.port && !field.is(':focus')) field.val(match[1]);
            state.port = match[1];
            $('#qb_open').attr('href', (/^https=true$/m.test(reply) ? 'https://' : 'http://') + location.hostname + ':' + state.port + '/');
        });
    });
    function run(op, value) {
        panel.find('button,input,select').prop('disabled', true);
        request(op, value).done(function (reply) {
            if (reply !== 'accepted') alert('The request was rejected. Check your input and the service status.');
            refresh();
        }).fail(failed);
    }
    $('#qb_watch').change(function () { run('watch', this.checked ? '1' : '0'); });
    $('#qb_auto').change(function () { run('auto', this.checked ? '1' : '0'); });
    panel.find('button').not('.storage-op').click(function () {
        var op = $(this).attr('data-op'), value = '', policy, reset = 'keep';
        if (op === 'format') {
            if (!state.token || prompt('Erase ALL data on the internal RWFS partition, including Entware and profiles? On ' + location.hostname + ', type ERASE RWFS to proceed.') !== 'ERASE RWFS') return;
            value = state.token + ':erase';
        }
        if (op === 'initvol' && !confirm('Create the user volume in the empty internal RWFS partition?')) return;
        if (op === 'secret') {
            request(op).done(function (reply) {
                alert(reply.trim() ? 'Username: ' + (state.user || 'admin') + '\nTemporary password: ' + reply.trim() :
                    'No temporary password is available. Use Recover WebUI access if needed.');
            }).fail(failed);
            return;
        }
        if (op === 'log' || op === 'download' || op === 'previous') {
            request(op === 'download' ? 'log' : op).done(function (r) {
                if (op !== 'download' || !r) { $('#qb_log').text(r || 'No log entries available.').show(); return; }
                var link = document.createElement('a');
                link.href = URL.createObjectURL(new Blob([r], {type:'text/plain'}));
                link.download = 'qbittorrent.log';
                link.click();
                setTimeout(function () { URL.revokeObjectURL(link.href); }, 5000);
            }).fail(failed);
            return;
        }
        if (op === 'clearlogs') {
            if (!confirm('Delete native qBittorrent logs and previous session output?')) return;
            $('#qb_log').empty().hide();
        }
        if (op === 'preset') value = $('#qb_preset').val();
        if (op === 'port') value = $('#qb_port').val();
        if (op === 'remove' && !confirm('Uninstall only the Entware qBittorrent package? Verify the native torrent list and paths first.')) return;
        if (op === 'import' || op === 'recover' || op === 'access') {
            policy = op === 'import' ? $('#qb_import').val() : $('#qb_access').val();
            if (op === 'recover') {
                if (!confirm('Reset the native WebUI password and restart the native client?')) return;
                policy = $('#qb_disable').prop('checked') ? 'off' : 'keep';
                reset = 'reset';
            }
            if (op === 'import') {
                if (!confirm('Stop Entware qBittorrent and copy its settings and torrent state?' +
                    (state.profile ? ' The current native profile will be moved to a backup on RWFS.' : ''))) return;
                if ($('#qb_reset').prop('checked')) reset = 'reset';
            }
            if (policy === 'edit') {
                policy = $('#qb_nets').val().replace(/\s/g, '');
                if (!/^\d[\d.,/]*$/.test(policy)) { alert('Enter IPv4 CIDR networks separated by commas.'); return; }
            }
            var bypass = policy === 'keep' ? (op === 'import' ? state.oldpolicy === 'true' && state.oldnets : state.policy === 'true' && state.nets) : policy !== 'off' && policy;
            if (bypass && !confirm('Devices in ' + bypass + ' can control qBittorrent without a WebUI password. Continue?')) return;
            value = policy + ':' + reset + ':' + (op === 'import' && state.profile ? 'replace' : 'new');
        }
        if (op === 'import') {
            if ($('#qb_optimize').prop('checked')) value += ':optimized';
            if ($('#qb_keep_log').prop('checked')) value += ':preserve';
        }
        run(op, value);
    });
    panel.find('button,input,select').prop('disabled', true);
    refresh();
}(jQuery));
