(function ($) {
    var watchLog=false,polling=false;
    var panel = $('#qbt_panel'), state = {};
    // Compare saved values for the other client. UDP and TCP have distinct namespaces.
    var rqPorts, qbPorts;
    function conflicts(q,r) {
        var list=[];
        if (!q || !r) return list;
        function check(port,protocol,role) {
            if (protocol==='TCP' && (port===q.port || port===q.nextport))
                list.push(protocol+' '+port+' (qBittorrent WebUI / rqbit '+role+')');
            if (port===q.peerport)
                list.push(protocol+' '+port+' (qBittorrent peer / rqbit '+role+')');
        }
        check(r[0],'TCP','WebUI');
        if(r[27]==='1')check(r[1],'TCP','peer');
        if(r[24]==='1')check(r[1],'UDP','uTP');
        if(r[8]==='1')check(r[2],'UDP','DHT');
        return list;
    }
    function agree(list) {
        return !list.length || confirm('Possible port conflict:\n'+list.join('\n')+
          '\nBoth clients may not be able to listen at the same time. Save anyway?');
    }
    function warnings() {
        var list=conflicts(qbPorts,rqPorts);
        $('#rq_conflicts').text(list.length?'Shared ports: '+list.join(', ')+'. Check before starting both clients.':'');
    }
    window.rqPortCheck=function(options,save) {
        if (save) return agree(conflicts(qbPorts,options));
        rqPorts=options;warnings();
    };
    var statusRow=$('#qb_status').closest('tr');
    var runtime=$('<tr><th>Runtime</th><td></td></tr>').insertAfter(panel.find('[data-op="start"]').closest('tr'));
    runtime.find('td').append($('#qb_memory'),$('#qb_last'));
    var auto=$('#qb_auto'), startup=auto.closest('td'), watch=$('#qb_watch').closest('tr');
    startup.prev().text('Startup');
    startup.wrapInner('<label></label>').append($('#qb_watch').closest('label'));
    statusRow.children('td').html('<span id="qb_status"></span> ').removeAttr('id').append(watch.find('button').detach());
    watch.remove();
    $('<div id="qb_restarts"></div>').insertAfter('#qb_memory');
    $('#qb_port').closest('td').prev().text('Ports');
    $('#qb_port').before('<span style="display:inline-block;width:155px">WebUI</span>');
    $('#qb_open').attr('rel','noopener');
    var migration=$('#qb_legacy').closest('td');
    migration.wrapInner('<div id="qb_migration" style="display:none"></div>');
    $('<button type="button" aria-controls="qb_migration" aria-expanded="false">Show options</button>')
      .attr('id','qb_migration_toggle').prependTo(migration).click(function(){
        var show=$(this).attr('aria-expanded')!=='true';
        $(this).attr('aria-expanded',String(show)).text(show?'Hide options':'Show options');
        $('#qb_migration').toggle(show);
      });
    $('<div id="qb_nextport" role="status"></div>').appendTo($('#qb_port').closest('td'));
    function request(op, value) {
        return $.ajax({type: 'POST', url: '/qbt.cgi', dataType: 'text',
            headers: {'X-Padavan-Qbt': '1'}, data: {op: op, value: value || ''}});
    }
    var storage = window.padavanStorage($, panel, 'qb', request, run, refresh, failed);
    function failed() { $('#qb_result').text('Request failed. Reload the page and check your administrator session.'); }
    window.padavanNetworks=function(value){
        var items=value.split(','), ok=true;
        $.each(items,function(i,item){
            var n=$.trim(item), match=/^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\/(\d{1,2})$/.exec(n);
            if(!match||+match[5]>32){ok=false;return false;}
            for(var k=1;k<=5;k++)if(+match[k]>255||String(+match[k])!==match[k])ok=false;
            items[i]=n;
        });
        return ok?items.join(','):'';
    };
    window.padavanMetrics=function(prefix,s){
        var t=Number(s.uptime_seconds);
        function rate(n){return (Number(n)/1048576).toFixed(2)+' MiB/s';}
        $('#'+prefix+'_uptime').text(isFinite(t)?'Uptime: '+Math.floor(t/3600)+'h '+Math.floor(t/60)%60+'m '+t%60+'s':'');
        $('#'+prefix+'_speeds').text(s.down_bps&&s.up_bps?'Download: '+rate(s.down_bps)+' · Upload: '+rate(s.up_bps):'');
        $('#'+prefix+'_torrents').text(s.active_count?'Active: '+s.active_count+' · Completed: '+s.completed_count+' · Seeding: '+s.seeding_count:'');
    };
    $('#qb_memory').before('<div id="qb_uptime"></div><div id="qb_torrents"></div><div id="qb_speeds"></div>');
    function drawRuntime(status){
        window.padavanMetrics('qb',status);
        var m=/([0-9]+) KiB RSS \/ ([0-9]+) KiB peak/.exec(status.memory||'');
        $('#qb_memory').text(m?'RSS: '+(m[1]/1024).toFixed(1)+' MiB · Peak: '+(m[2]/1024).toFixed(1)+' MiB':status.memory||'');
        $('#qb_restarts').text('Watchdog restarts since boot: '+(status.restarts || '0'));
        $('#qb_last').text('Last unexpected exit: ' + (status.last || 'none since boot'));
    }
    function display(status) {
        state = status;
        var ready = status.rwfs && status.usb, running = !!status.running;
        var label = !status.rwfs ? 'Waiting for RWFS' : !status.usb ? 'Waiting for download drive' : running ? 'Running' : 'Stopped';
        $('#qb_status').text(status.version + ' — ' + label);
        $('#qb_auto').prop('checked', status.auto === '1');
        qbPorts=status;warnings();
        $('#qb_port').val(status.nextport || status.port);
        $('#qb_nextport').text(status.nextport && running?'Active: '+status.port+' · Next start: '+status.nextport:'');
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
        disable('secret', !running); disable('recover', !ready || !status.profile);
        $('#qb_watch').prop('checked', status.watch !== '0');
        drawRuntime(status);
        $('#qb_applied').text('Last preset: ' + (status.preset || 'custom') + '. Edit individual values in WebUI.');
        $('#qb_logging').text(status.logging === 'custom' ? 'Custom path. Viewer shows native logs only.' : 'Native logs (filtered)');
        $.each(['preset', 'nativelog', 'clearlogs'], function (_, op) { disable(op, running || status.pending || !status.profile); });
        disable('watch', !status.rwfs);
        if (running || status.pending) {
            panel.find('input,select,[data-op="port"],[data-op="recover"],[data-op="import"],[data-op="remove"],[data-op="format"],[data-op="initvol"]').prop('disabled', true);
        }
        $('#qb_result').text(status.result || '');
    }
    var savingAccess = false;
    window.qbBeforeApply = function (next) {
        if (savingAccess) return false;
        if (!state.version || state.running || state.pending || state.busy) return true;
        var bypass = $('#qb_access').val() === 'edit';
        var policy = bypass ? window.padavanNetworks($('#qb_nets').val()) : 'off';
        if (!policy) { alert('Enter IPv4 CIDR networks separated by commas.'); return false; }
        if (bypass === (state.policy === 'true') &&
            (!bypass || policy === window.padavanNetworks(state.nets || ''))) return true;
        if (!state.profile) { alert('Start qBittorrent once or import a profile first.'); return false; }
        if (bypass && !confirm('Devices in ' + policy + ' can control qBittorrent without a WebUI password. Continue?')) return false;
        savingAccess = true;
        var locked = panel.find('button,input,select').filter(':enabled').prop('disabled', true);
        var result = $('#qb_result').text('Saving WebUI access settings...');
        function finish(ok) {
            savingAccess = false;
            locked.prop('disabled', false);
            result.text(ok ? 'WebUI access saved.' : 'Could not verify WebUI access. Check the profile and retry.');
            if (ok) {
                state.policy = String(bypass);
                state.nets = bypass ? policy : '';
                $('#qb_policy').text(bypass ? 'Login bypass: ' + policy : 'Password required');
                next();
            } else alert(result.text());
        }
        // The CGI accepts a background job. Verify the persisted policy before submitting the form.
        function verify(left) {
            request('status').done(function (reply) {
                if (/^busy=1$/m.test(reply) && left) {
                    setTimeout(function () { verify(left - 1); }, 300);
                    return;
                }
                var nets = /^nets=(.*)$/m.exec(reply);
                finish(!/^busy=1$/m.test(reply) && /^result=access completed\.$/m.test(reply) &&
                    (bypass ? /^policy=true$/m.test(reply) && nets && window.padavanNetworks(nets[1]) === policy :
                              /^policy=false$/m.test(reply)));
            }).fail(function () { finish(false); });
        }
        request('access', policy + ':keep:new').done(function (reply) {
            if ($.trim(reply) === 'accepted') verify(30);
            else finish(false);
        }).fail(function () { finish(false); });
        return false;
    };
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
    $('<button type="button">Hide log</button>').insertBefore('#qb_log').click(function(){watchLog=false;$('#qb_log').hide();});
    setInterval(function(){
        if(document.hidden||polling||state.busy||!state.running)return;
        var previous=state;
        polling=true;
        request('status').done(function(reply){
            if(previous!==state)return;
            var s={};
            $.each(reply.split('\n'),function(_,line){var i=line.indexOf('=');if(i>0)s[line.slice(0,i)]=line.slice(i+1);});
            if(s.version)drawRuntime(s);
            if(watchLog&&$('#qb_log').is(':visible'))request('log').done(function(r){
                if(watchLog)$('#qb_log').text(r||'No log entries available.');
            });
        }).always(function(){polling=false;});
    },10000);
    // Update only the port and link when returning from the WebUI.
    $(window).bind('focus', function () {
        var previous = state;
        if (!previous.running || previous.busy) return;
        request('status').done(function (reply) {
            var match = /^port=([0-9]+)$/m.exec(reply);
            if (!match || previous !== state || !/^running=1$/m.test(reply) || /^busy=1$/m.test(reply)) return;
            var field = $('#qb_port');
            if (!previous.nextport && field.val() === previous.port && !field.is(':focus')) field.val(match[1]);
            var peer = /^peerport=([0-9]+)$/m.exec(reply);
            state.peerport=peer && peer[1];
            state.port = match[1];warnings();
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
    panel.find('button').filter('[data-op]').not('.storage-op,#qb_migration_toggle').click(function () {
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
            if(op!=='download')watchLog=op==='log';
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
        if (op === 'port') {
            value = $('#qb_port').val();
            if (!agree(conflicts({port:value},rqPorts))) return;
        }
        if (op === 'remove' && !confirm('Uninstall only the Entware qBittorrent package? Verify the native torrent list and paths first.')) return;
        if (op === 'import' || op === 'recover') {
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
                policy = window.padavanNetworks($('#qb_nets').val());
                if (!policy) { alert('Enter IPv4 CIDR networks separated by commas.'); return; }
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
