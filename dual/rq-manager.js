(function ($) {
    var panel=$('#rq_panel'), saved={}, seq=0, dirty=false, busy=false, saving=false, browsing=false, pending="", tries=0, timer;
    var labels=['WebUI','Peer TCP / uTP','DHT UDP','Peers per torrent','Global peer limit','Worker threads','Blocking threads','Concurrent initializations','DHT','Save DHT state','Fast Resume (experimental)','Pre-allocate download files','After RWFS and the download drive are mounted','Restart after unexpected exit','Retry delay (seconds)','Retries per 10 minutes','Download KiB/s (0 = unlimited)','Upload KiB/s (0 = unlimited)','Local peer discovery','UPnP port forwarding','IPv4 only','Log level','Log size in MiB (one backup)','Disable torrent persistence','Enable uTP (experimental)','Receive KiB','Send maximum KiB','Enable TCP'];
    var max=[65535,65535,65535,200,512,4,32,4,1,1,1,1,1,1,600,10,1000000,1000000,1,1,1,2,4,1,1,1024,1024,1];
    function el(k){return $('#rq_'+k);}
    function min(i){return i<3?1024:i===14?5:i<8||i===15||i===22?1:0;}
    $.each([12,13,0,1,2,3,4,5,6,7,8,9,10,11,14,15,16,17,18,19,20,21,22,23,27,24,25,26],function(_,i){
        var box=$('<label>').appendTo(el(i===24||i===27?'proto':i>24?'buf':i<3?'ports':i===12||i===13?'boot':'advanced'));
        var field=max[i]===1?$('<input type="checkbox">'):i===21?$('<select><option value="0">Error</option><option value="1">Warning</option><option value="2">Info</option></select>'):$('<input type="number">').attr({min:min(i),max:max[i]}).css('width','95px');
        if(i===25||i===26){
            field=$('<select>').css('width','95px');
            $.each([64,128,256,512,1024],function(_,n){field.append($('<option>').val(n).text(n));});
        }
        field.attr('id','rq_'+i).addClass('rq_edit').appendTo(box);
        if(i<3||i===25||i===26)box.prepend($('<span>').text(labels[i]).css({display:'inline-block',width:'155px'}));
        else box.append(document.createTextNode(' '+labels[i]));
    });
    function decode(x){try{return decodeURIComponent(x.replace(/../g,function(b){return '%'+b;}));}catch(e){return '[unknown]';}}
    function encode(x){return x.replace(/./g,function(c){return c.charCodeAt(0).toString(16);});}
    function msg(x){el('result').text(x);}
    function fail(){pending='';target();msg('Request failed. Check administrator login and USB status.');}
    function post(op,value){return $.ajax({type:'POST',url:'/qbt.cgi',dataType:'text',headers:{'X-Padavan-Qbt':'1'},data:{op:'rq_'+op,value:value||''}}).fail(fail);}
    function storageRun(op,value){
        if(busy||saving||browsing)return;
        browsing=true; ++seq;
        panel.find('.storage-op').prop('disabled',true);
        el('drive').prop('disabled',true);
        target();
        post('folder',op==='drive'?'d:'+value+':':(op==='mkdir'?'c:':'f:')+value)
          .done(function(x){
              if($.trim(x)!=='accepted'){storage(saved,busy||!saved.rwfs);msg('Save failed. Check the drive and folder.');return;}
              refresh(true);
          }).fail(function(){storage(saved,busy||!saved.rwfs);})
          .always(function(){browsing=false;target();});
    }
    var storage=window.padavanStorage($,panel,'rq',post,storageRun,function(){refresh(true);},fail);
    function target(){
        var editable=!busy&&!saving&&el(24).prop('checked');
        el('buffers').toggle(editable);
        el(25).add(el(26)).prop('disabled',!editable);
        var locked=!!(pending||saving||browsing);
        el('clear').prop('disabled',busy||locked||!saved.ready);
        el('start').prop('disabled',busy||locked||!saved.ready||!saved.rwfs);
        el('stop').prop('disabled',!busy||locked);
        el('restart').prop('disabled',!busy||locked||!saved.ready);
        el('nets').prop('disabled',busy||saving||el('access').val()!=='edit');
        var temporary=!!saved.running&&!saved.custom;
        el('secret').toggle(temporary).prop('disabled',!temporary||locked);
        el('start').attr('title',dirty?'Save changes and start':'Start rqbit');
    }
    function refresh(locationOnly){
        if(saving)return;
        clearTimeout(timer);
        browsing=false;
        var id=++seq;
        post('status').done(function(x){
            if(id!==seq)return;
            var st={volumes:[]};
            $.each(x.split('\n'),function(_,line){
                var pos=line.indexOf('='), k=line.slice(0,pos), v=line.slice(pos+1);
                if(k==='volume')st.volumes.push(v);
                else if(pos>0)st[k]=v;
            });
            if(!st.options){fail();return;}
            st.chosen=st.drive;st.bound=!!st.bound;
            saved=st;busy=!!(st.running||st.armed);
            if(pending){
                if((pending==='stop'&&!busy&&/^Stopped/.test(st.result))||(pending!=='stop'&&st.running)||++tries>=25||
                    (!busy&&st.result&&/in use|failed|timed out|Exited/i.test(st.result)))pending='';
                else timer=setTimeout(function(){refresh(true);},800);
            }
            storage(st,busy||!st.rwfs||!!pending);
            var a=st.options.split(':');
            if(!locationOnly||!dirty||busy){
            dirty=false;
            $.each(a,function(i,v){if(max[i]===1)el(i).prop('checked',v==='1');else el(i).val(v);});
            el('access').val(st.bypass?'edit':'off');
            el('nets').val(st.bypass||st.range||'');
            el('user').val(decode(st.user));el('pass').val('');el('random').prop('checked',false);
            }
            el('policy').text((st.bypass?'Login bypass: '+st.bypass+' · ':st.invalidnet?'LAN changed, bypass disabled · ':'')+(st.custom?'Saved password active':'Temporary password on each start'));
            el('status').text(st.result==='Stopping'?'Stopping ':st.running?'Running ':st.armed?'Starting / waiting ':'Stopped ');
            window.padavanMetrics('rq',st);
            function mib(n){return n?(Number(n)/1024).toFixed(1)+' MiB':'—';}
            el('memory').text(st.running?'RSS: '+mib(st.rss)+' · Peak: '+mib(st.peak):'');
            el('peers').text(st.running?'Active peers · TCP: '+(st.live_tcp||'—')+' · uTP: '+(st.live_utp||'—'):'');
            el('dht').text(!st.running?'':a[8]==='0'?'DHT off':'DHT nodes: '+(st.routing_table_size||'—')+' · Pending requests: '+(st.outstanding_requests||'—'));
            el('restarts').text('Watchdog restarts since boot: '+(st.restarts||'0'));
            el('last').text('Last error: '+(st.last||'none since boot'));
            window.rqPortCheck(a,false);
            el('web').attr('href','http://'+st.lan+':'+a[0]+'/web/').toggle(!!st.running);
            panel.find('.rq_edit').prop('disabled',busy);


            msg(pending?'Waiting for '+pending+'…':!st.rwfs?'RWFS unavailable. Mount it in the qBittorrent section.':st.drive&&!st.bound?'Select Browse folders and save a folder.':st.drive&&!st.ready?'Saved drive or folder is unavailable.':!st.drive?'Save a drive and folder before starting.':st.result||'Ready');
            target();
        });
    }
    function act(op,v){
        if(pending||saving||browsing)return;
        ++seq;pending=op;tries=0;target();
        panel.find('.rq_edit').prop('disabled',true);
        msg('Waiting for '+op+'…');
        post(op,v).done(function(x){
            if($.trim(x)!=='accepted'){
                pending='';target();panel.find('.rq_edit').prop('disabled',busy);
                msg('Operation failed. Refresh status and check the drive, folder and ports.');return;
            }
            timer=setTimeout(function(){refresh(false);},800);
        });
    }
    panel.find('.rq_edit').not('button').on('change input',function(){dirty=true;target();});
    el('toggle').click(function(){el('advanced').toggle();});
    el('refresh').click(function(){refresh(true);});
    $.each(['start','stop','restart'],function(_,op){el(op).click(function(){
        if(op==='start'&&dirty){
            if(confirm('Save rqbit settings and start?'))saveSettings(function(){act('start');});
        }else act(op);
    });});
    function saveSettings(next){
        el('result')[0].scrollIntoView({block:'nearest'});
        if(saving)return;
        if(browsing){msg('Wait for the folder list.');return;}
        if(!saved.rwfs){msg('RWFS is unavailable.');return;}
        var user=el('user').val(), pw=el('pass').val(), nums=[], problem='';
        if(!/^[a-zA-Z0-9._-]{1,24}$/.test(user)){msg('Use letters, digits, dot, underscore or dash for login.');return;}
        if(pw&&!/^[ -~]{12,48}$/.test(pw)){msg('Use 12–48 printable ASCII characters for the password.');return;}
        if(el('random').prop('checked')&&pw){msg('Choose a password or generated login.');return;}
        $.each(max,function(i,m){
            var n=m===1?(el(i).prop('checked')?'1':'0'):el(i).val();
            if(!/^(0|[1-9][0-9]*)$/.test(n)||+n<min(i)||+n>m){problem=labels[i]+' must be '+min(i)+'–'+m;return false;}
            nums.push(n);
        });
        if(problem){msg(problem);return;}
        if(nums[0]===nums[1]){msg('Choose distinct TCP ports.');return;}
        if(nums[24]==='0'&&nums[27]==='0'){msg('Enable TCP or uTP.');return;}
        if(nums[24]==='1'&&nums[8]==='1'&&nums[1]===nums[2]){msg('Choose separate UDP ports for uTP and DHT.');return;}
        if(nums[23]==='1'&&nums[10]==='1'){msg('Turn off Fast Resume before disabling session storage.');return;}
        if(!window.rqPortCheck(nums,true))return;
        var cidr=el('access').val()==='edit'?window.padavanNetworks(el('nets').val()):'';
        if(el('access').val()==='edit'){
            if(!cidr||cidr.split(',').length>8){
                msg('Enter up to 8 IPv4 CIDR networks separated by commas.');return;
            }
            if(cidr!==saved.bypass&&!confirm('Allow devices in '+cidr+' to control rqbit without a password?'))return;
        }
        var value=['0',encode(cidr),encode(user),el('random').prop('checked')?'0':encode(pw),nums.join(':')].join(':');
        if(value.length>633){msg('Choose a shorter folder path.');return;}
        saving=true; ++seq;target();
        panel.find('.rq_edit').prop('disabled',true);
        msg('Saving rqbit settings...');
        post('save',value).always(function(){
            saving=false;panel.find('.rq_edit').prop('disabled',false);target();
        }).done(function(x){
            if($.trim(x)!=='accepted'){msg('Save failed. Check the LAN subnet, RWFS and folder.');return;}
            dirty=false;el('pass').val('');msg('');
            next();
        });
    }
    window.rqBeforeApply=function(next){
        if(saving||browsing)return false;
        if(!dirty||busy)return true;
        saveSettings(next);
        return false;
    };
    el('apply_access').click(function(){saveSettings(function(){refresh(false);});});
    el('access').change(target);
    el('secret').click(function(){post('secret').done(function(x){alert($.trim(x)||'No temporary password.');});});
    var liveLog=false, logSeq=0;
    el('hide').click(function(){liveLog=false;logSeq++;el('text').hide();});
    el('clear').click(function(){
        if(!busy&&confirm('Delete current and previous rqbit logs?')){
            el('hide').click();
            post('folder','c1ea').done(function(x){if($.trim(x)==='accepted')refresh(true);else msg('Could not clear logs.');});
        }
    });
    setInterval(function(){
        if(document.hidden||saving||pending||browsing||dirty||$.active)return;
        if(busy)refresh(true);
        if(liveLog&&el('text').is(':visible'))viewLog(false,true);
    },10000);
    function viewLog(previous,auto){
        liveLog=!previous;
        var seqNo=++logSeq;
        post('log',previous?'1':'').done(function(x){
        if(seqNo!==logSeq)return;
        var node=el('text')[0],follow=!auto||node.scrollHeight-node.scrollTop-node.clientHeight<10;
        var box=el('text').text(x||(previous?'No previous log.':'No log messages.')).show();
        if(follow)box.scrollTop(box[0].scrollHeight);
    });}
    el('log').click(function(){viewLog(false);});
    el('previous').click(function(){viewLog(true);});
    el('download').click(function(){post('log').done(function(x){
        var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([x],{type:'text/plain'}));a.download='rqbit.log';a.click();setTimeout(function(){URL.revokeObjectURL(a.href);},3000);
    });});
    panel.find('button,input,select').not('#rq_refresh,#rq_toggle,#rq_log,#rq_previous,#rq_download,#rq_hide').prop('disabled',true);
    refresh();
}(jQuery));
