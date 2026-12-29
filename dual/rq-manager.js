(function ($) {
    var panel=$('#rq_panel'), saved={}, path='', seq=0, dirty=false, busy=false;
    var labels=['WebUI','Peer TCP','DHT UDP','Peers per torrent','Global peer limit','Worker threads','Blocking threads','Concurrent initializations','DHT','Save DHT state','Fast Resume (experimental)','Pre-allocate download files','Start automatically after USB and RWFS mount','Watchdog','Retry delay (seconds)','Retries per 10 minutes','Download KiB/s (0 = unlimited)','Upload KiB/s (0 = unlimited)','Local peer discovery','UPnP port forwarding','IPv4 only','Log level','Log size in MiB (one backup)','Disable torrent persistence'];
    var max=[65535,65535,65535,200,512,4,32,4,1,1,1,1,1,1,600,10,1000000,1000000,1,1,1,2,4,1];
    function el(k){return $('#rq_'+k);}
    function min(i){return i<3?1024:i===14?5:i<8||i===15||i===22?1:0;}
    $.each([12,13,0,1,2,3,4,5,6,7,8,9,10,11,14,15,16,17,18,19,20,21,22,23],function(_,i){
        var box=$('<label>').appendTo(el(i<3?'ports':i===12||i===13?'boot':'advanced'));
        var field=max[i]===1?$('<input type="checkbox">'):i===21?$('<select><option value="0">Error</option><option value="1">Warning</option><option value="2">Info</option></select>'):$('<input type="number">').attr({min:min(i),max:max[i]}).css('width','95px');
        field.attr('id','rq_'+i).addClass('rq_edit').appendTo(box);
        box.append(document.createTextNode(' '+labels[i]));
    });
    function decode(x){try{return decodeURIComponent(x.replace(/../g,function(b){return '%'+b;}));}catch(e){return '[unknown]';}}
    function encode(x){return x.replace(/./g,function(c){return c.charCodeAt(0).toString(16);});}
    function msg(x){el('result').text(x);}
    function fail(){msg('Request failed. Check administrator login and USB status.');}
    function post(op,value){return $.ajax({type:'POST',url:'/qbt.cgi',dataType:'text',headers:{'X-Padavan-Qbt':'1'},data:{op:'rq_'+op,value:value||''}}).fail(fail);}
    function pick(){var c=el('child').val();return c?path+(path?'2f':'')+c:path;}
    function target(){
        var v=el('drive').find(':selected').data('root'), full=v?v+'/'+decode(pick()):'';
        el('path').text(full); el('save').text(full?'Save settings to RWFS · Download to '+full:'Select USB drive');
        el('save').prop('disabled',busy||!full||!saved.rwfs);
        el('open').prop('disabled',busy||!el('child').val());el('up').prop('disabled',busy||!path);
        el('start').prop('disabled',busy||dirty||!saved.ready);
    }
    function browse(next){
        var id=++seq;
        post('list',el('drive').val()+':'+next).done(function(x){
            if(id!==seq)return;
            var rows=$.trim(x).split('\n');
            if(rows.shift()!=='OK'){msg('Cannot open this USB folder.');return;}
            var c=el('child').empty().append($('<option>').val('').text('Current folder'));
            $.each(rows.sort(),function(_,n){if(n && decode(n)!=='.padavan-rqbit')c.append($('<option>').val(n).text(decode(n)));});
            path=next;el('picker').show();target();
        });
    }
    function refresh(){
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
            msg(!st.rwfs?'RWFS unavailable. Mount it in the qBittorrent section.':st.drive&&!st.ready?'Saved drive or folder is unavailable.':st.result||'Select a folder and save before starting.');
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
    el('drive').change(function(){++seq;path='';el('child').empty();el('picker').hide();target();});
    el('child').change(target);
    el('browse').click(function(){browse(path);});el('open').click(function(){browse(pick());});
    el('up').click(function(){var b=path.match(/../g)||[];while(b.length && b.pop()!=='2f'){}browse(b.join(''));});
    el('toggle').click(function(){el('advanced').toggle();});
    el('refresh').click(refresh);
    $.each(['start','stop','restart'],function(_,op){el(op).click(function(){act(op);});});
    el('save').click(function(){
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
        if(nums[23]==='1'&&nums[10]==='1'){msg('Turn off Fast Resume before disabling session storage.');return;}
        var value=[el('drive').val(),pick(),encode(user),el('random').prop('checked')?'0':encode(pw),nums.join(':')].join(':');
        if(value.length>633){msg('Choose a shorter folder path.');return;}
        act('save',value);
    });
    el('secret').click(function(){post('secret').done(function(x){alert($.trim(x)||'No temporary password.');});});
    el('log').click(function(){post('log').done(function(x){el('text').text(x||'No log messages.').show();});});
    el('download').click(function(){post('log').done(function(x){
        var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([x],{type:'text/plain'}));a.download='rqbit.log';a.click();setTimeout(function(){URL.revokeObjectURL(a.href);},3000);
    });});
    panel.find('button,input,select').not('#rq_refresh,#rq_toggle,#rq_log,#rq_download').prop('disabled',true);
    refresh();
}(jQuery));
