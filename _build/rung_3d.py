"""Trò chơi 3D "Rừng ngập mặn". Trang tĩnh ở _build/tinh/rung-ngap-man/, đóng từ hocsauonha: tro-choi/rung-ngap-man/dong.mjs <đường dẫn repo này>.
Mã nguồn chỉ có bên hocsauonha, đừng sửa tệp trong _build/tinh. Giao diện game chỉ có tiếng Việt."""
import os
import shutil

DUONG = '/rung-ngap-man/'
BAI = ('st-07', 'lo-07')
THE = (('Đi dạo rừng ngập mặn 3D', 'Đi cầu gỗ theo thủy triều, ghi sổ 10 điều, rồi thả sóng xem rừng giúp bờ biển thế nào.', 'Trò chơi 3D'),
       ('3D mangrove walk (in Vietnamese)', 'Follow the tide along a boardwalk, note 10 things, then send waves through the forest.', '3D game'))


def chep(out):
    shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tinh', 'rung-ngap-man'), os.path.join(out, 'rung-ngap-man'))


def the(en):
    a, b, _c = THE[en]
    return f'<a class="card" href="{DUONG}"><strong>{a}</strong><span class="small muted">{b}</span></a>'


def noi(en):
    a, b, _c = THE[en]
    return f'<aside class="box no-print"><strong>{"Play" if en else "Chơi thử"}:</strong> <a href="{DUONG}">{a}</a>. {b}</aside>'
