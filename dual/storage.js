window.padavanStorage = function ($, panel, prefix, request, run, refresh, failed) {
    var state = {};
    function field(name) { return $('#' + prefix + '_' + name); }
    function button(op) { return panel.find('[data-op="' + op + '"]'); }
    var path = '', drivePath = '', generation = 0;
    var childList = field('child'), saveFolder = panel.find('[data-op="folder"]');
    function selectedPath() {
        var child = childList.val();
        return child ? path + (path ? '2f' : '') + child : path;
    }
    function updateFolderTarget() {
        var target = selectedPath();
        saveFolder.text('Save ' + drivePath + '/' + decode(target));
        panel.find('[data-op="openfolder"]').prop('disabled', !childList.val());
        panel.find('[data-op="parent"]').prop('disabled', !path);
    }
    childList.change(updateFolderTarget);
    field('drive').change(function () {
        generation++;
        field('browser').hide();
    });
    function decode(hex) {
        try { return decodeURIComponent(hex.replace(/../g, function (x) { return '%' + x; })); }
        catch (e) { return '[unrecognized name]'; }
    }
    function encode(s) {
        return encodeURIComponent(s).replace(/%([0-9A-F]{2})|([^%])/g, function (_, h, c) {
            return h ? h.toLowerCase() : ('0' + c.charCodeAt(0).toString(16)).slice(-2);
        });
    }
    function showFolders(next) {
        var g = ++generation, key = state.chosen;
        field('browser').hide();
        request('list', key + ':' + next).done(function (r) {
            if (g !== generation || key !== state.chosen) return;
            var rows = r.trim().split('\n');
            if (rows.shift() !== 'OK') { alert('Folder is unavailable. Refresh drives.'); return; }
            path = next;
            field('here').text('/' + decode(path));
            var choices = childList.empty();
            choices.append($('<option>').val('').text('Current folder'));
            rows.sort().forEach(function (name) { if (decode(name)==='.padavan-rqbit') return; choices.append($('<option>').val(name).text(decode(name))); });
            childList.val('');
            updateFolderTarget();
            field('browser').show();
        }).fail(failed);
    }

    panel.find('[data-op]').filter(function () {
        return /^(drive|rescan|browse|parent|openfolder|folder|mkdir)$/.test($(this).attr('data-op'));
    }).addClass('storage-op').click(function () {
        var op = $(this).attr('data-op'), value = '';
        if (op === 'browse') {
            if (field('drive').val() !== state.chosen) { alert('Save the drive selection first.'); return; }
            showFolders(''); return;
        }
        if (op === 'openfolder') {
            if (childList.val()) showFolders(selectedPath());
            return;
        }
        if (op === 'parent') {
            var parts = path.match(/../g) || [];
            showFolders(parts.slice(0, Math.max(0, parts.lastIndexOf('2f'))).join(''));
            return;
        }
        if (op === 'folder' || op === 'mkdir') {
            var dest = op === 'folder' ? selectedPath() : path;
            if (op === 'mkdir') {
                var name = field('newdir').val();
                if (!name || name === '.' || name === '..' || /[\/\x00-\x1f\x7f]/.test(name)) {
                    alert('Enter a single folder name.'); return;
                }
                dest += (dest ? '2f' : '') + encode(name);
            }
            if (dest.length > 600) { alert('The selected path is too long.'); return; }
            value = state.chosen + ':' + dest;
        }
        if (op === 'rescan') { refresh(); return; }
        if (op === 'drive') {
            value = field('drive').val();
            if (!value) { alert('Select a writable USB drive first.'); return; }
        }

        generation++;
        run(op, value);
    });
    return function (status, locked) {
        state = status;
        generation++;
        field('browser').hide();
        field('newdir').val('').prop('disabled',locked);
        childList.prop('disabled',locked);
        var drives = field('drive').empty();
        drives.append($('<option>').val('').text('Select a writable USB drive'));
        drivePath = '';
        $.each(status.volumes, function (_, row) {
            var fields = row.split('|'), key = fields.shift(), fs = fields.shift();
            var path = fields.join('|').replace(/\\([0-7]{3})/g, function (_, n) { return String.fromCharCode(parseInt(n, 8)); });
            if (key === status.chosen) drivePath = path;
            drives.append($('<option>').val(key).text(path + ' (' + fs + ')'));
        });
        drives.val(drivePath ? status.chosen : '');

        field('dest').text(status.bound===false ? 'Choose a folder on the saved drive' : '/' + decode(status.folder || '') + ' on the saved drive');
        drives.prop('disabled', locked || !status.volumes.length);
        panel.find('.storage-op').prop('disabled',locked);
        button('rescan').prop('disabled',!!status.busy);
        button('drive').prop('disabled',locked || !status.volumes.length);
        button('browse').prop('disabled',locked || !drivePath);
    };
};
