def use_page_apply(html):
    button = '<button type="button" data-op="access">Apply access settings</button>'
    label = '<label><input type="checkbox" id="qb_disable">'
    assert html.count(button) == html.count(label) == 1
    return html.replace(button, '').replace(label, label.replace('<label>', '<label class="login-check">'))
