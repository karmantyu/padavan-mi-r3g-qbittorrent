(function ($) {
    var panel=$('#rq_panel'), saved={}, path='', seq=0, dirty=false, busy=false, saving=false, browsing=false;
    var labels=['WebUI','Peer TCP / uTP','DHT UDP','Peers per torrent','Global peer limit','Worker threads','Blocking threads','Concurrent initializations','DHT','Save DHT state','Fast Resume (experimental)','Pre-allocate download files','Start automatically after USB and RWFS mount','Watchdog','Retry delay (seconds)','Retries per 10 minutes','Download KiB/s (0 = unlimited)','Upload KiB/s (0 = unlimited)','Local peer discovery','UPnP port forwarding','IPv4 only','Log level','Log size in MiB (one backup)','Disable torrent persistence','Enable uTP (experimental)','Receive KiB','Send maximum KiB','Enable TCP'];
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
    function fail(){msg('Request failed. Check administrator login and USB status.');}
    function post(op,value){return $.ajax({type:'POST',url:'/qbt.cgi',dataType:'text',headers:{'X-Padavan-Qbt':'1'},data:{op:'rq_'+op,value:value||''}}).fail(fail);}
    function pick(){var c=el('child').val();return c?path+(path?'2f':'')+c:path;}
    function target(){
        var v=el('drive').find(':selected').data('root'), full=v?v+'/'+decode(pick()):'';
        el('path').text(full); el('save').text(full?'Save rqbit settings · Download to '+full:'Save rqbit settings');
        el('save').prop('disabled',busy||saving||browsing||!saved.rwfs);
        el('hint').text(full?'':(saved.drive?'Saved location will be kept. ':'')+(el('drive').children().length===1?'No writable USB drive. Connect one and click Refresh.':'Choose a drive or click Browse to select a folder.'));
        el(25).add(el(26)).prop('disabled',busy||saving||!el(24).prop('checked'));
        el('open').prop('disabled',busy||!el('child').val());el('up').prop('disabled',busy||!path);
        el('start').prop('disabled',busy||dirty||saving||browsing||!saved.ready);
    }
    function browse(next){
        if(!el('drive').val()){
            var dr=el('drive');
            if(dr.children().length!==2){dr.focus();msg(dr.children().length===1?'No writable USB drive. Connect it and click Refresh.':'Choose a drive from the list first.');return;}
            dr.val(dr.children().last().val()).change();
        }
        browsing=true;target();
        var id=++seq;
        post('list',el('drive').val()+':'+next).done(function(x){
            if(id!==seq)return;
            var rows=$.trim(x).split('\n');
            if(rows.shift()!=='OK'){msg('Cannot open this USB folder.');return;}
            var c=el('child').empty().append($('<option>').val('').text('Current folder'));
            $.each(rows.sort(),function(_,n){if(n && decode(n)!=='.padavan-rqbit')c.append($('<option>').val(n).text(decode(n)));});
            path=next;dirty=true;el('picker').show();msg('Select a folder, then save. Open shows subfolders.');
        }).always(function(){if(id===seq){browsing=false;target();}});
    }
    function refresh(){
        if(saving)return;
        browsing=false;
        var id=++seq;
        post('status').done(function(x){
            if(id!==seq)return;
            var st={},dr=el('drive').empty().append($('<option>').val('').text('Choose a drive'));
            $.each(x.split('\n'),function(_,line){
                var pos=line.indexOf('='), k=line.slice(0,pos), v=line.slice(pos+1);
                if(k==='volume'){
                    var a=v.split('|'), root=a.slice(2).join('|').replace(/\\040/g,' ');
                    dr.append($('<option>').data('root',root).text(root+' ('+a[1]+')').val(a[0]));
                }else if(pos>0)st[k]=v;
            });
            if(!st.options){fail();return;}
            saved=st;dirty=false;busy=!!(st.running||st.armed);
            dr.val(st.drive||'');path=st.folder||'';
            if(!dr.val())path='';
            el('picker').hide();el('child').empty();
            var a=st.options.split(':');
            $.each(a,function(i,v){if(max[i]===1)el(i).prop('checked',v==='1');else el(i).val(v);});
            el('user').val(decode(st.user));el('pass').val('');el('random').prop('checked',false);
            el('policy').text(st.custom?'Saved password active':'Temporary password on each start');
            el('status').text(st.running?'Running · '+(Number(st.rss||0)/1024).toFixed(1)+' MiB ':st.armed?'Starting / waiting ':'Stopped ');
            el('web').attr('href','http://'+st.lan+':'+a[0]+'/web/').toggle(!!st.running);
            panel.find('.rq_edit').prop('disabled',busy);
            el('stop').prop('disabled',!busy);el('restart').prop('disabled',!busy||!st.ready);
            el('secret').toggle(!!st.running&&!st.custom);
            msg(!st.rwfs?'RWFS unavailable. Mount it in the qBittorrent section.':st.drive&&!st.ready?'Saved drive or folder is unavailable.':st.result||'You can save settings now. Select a USB folder before starting.');
            target();
        });
    }
    function act(op,v){
        ++seq;
        post(op,v).done(function(x){
            if($.trim(x)!=='accepted'){msg('Operation failed. Check settings, USB and RWFS.');return;}
            msg('Applying...');setTimeout(refresh,op==='save'?100:1600);
        });
    }
    panel.find('.rq_edit').not('button').on('change input',function(){dirty=true;target();});
    el('drive').change(function(){++seq;browsing=false;path='';el('child').empty();el('picker').hide();target();});
    el('child').change(target);
    el('browse').click(function(){browse(path);});el('open').click(function(){browse(pick());});
    el('up').click(function(){var b=path.match(/../g)||[];while(b.length && b.pop()!=='2f'){}browse(b.join(''));});
    el('toggle').click(function(){el('advanced').toggle();});
    el('refresh').click(refresh);
    $.each(['start','stop','restart'],function(_,op){el(op).click(function(){act(op);});});
    function saveSettings(next){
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
        var disk=el('drive').val(), folder=pick();
        var keep=!disk||(disk===saved.drive&&folder===saved.folder&&saved.ready);
        var value=[keep?'0':disk,keep?'':folder,encode(user),el('random').prop('checked')?'0':encode(pw),nums.join(':')].join(':');
        if(value.length>633){msg('Choose a shorter folder path.');return;}
        saving=true; ++seq;
        panel.find('.rq_edit').prop('disabled',true);
        msg('Saving rqbit settings...');
        post('save',value).always(function(){
            saving=false;panel.find('.rq_edit').prop('disabled',false);target();
        }).done(function(x){
            if($.trim(x)!=='accepted'){msg('Save failed. Check RWFS and the selected folder.');return;}
            dirty=false;el('pass').val('');msg('Saved');
            if(next)next();else refresh();
        });
    }
    el('save').click(function(){saveSettings();});
    window.rqBeforeApply=function(next){
        if(saving||browsing)return false;
        if(!dirty||busy)return true;
        saveSettings(next);
        return false;
    };
    el('secret').click(function(){post('secret').done(function(x){alert($.trim(x)||'No temporary password.');});});
    el('log').click(function(){post('log').done(function(x){el('text').text(x||'No log messages.').show();});});
    el('download').click(function(){post('log').done(function(x){
        var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([x],{type:'text/plain'}));a.download='rqbit.log';a.click();setTimeout(function(){URL.revokeObjectURL(a.href);},3000);
    });});
    panel.find('button,input,select').not('#rq_refresh,#rq_toggle,#rq_log,#rq_download').prop('disabled',true);
    refresh();
}(jQuery));
