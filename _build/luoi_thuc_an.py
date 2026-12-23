"""Mô hình "Bỏ một loài khỏi lưới thức ăn" (ruộng lúa, 9 loài). Quy tắc tự đặt, không phải số đo ngoài đồng.
Đọc được khi tắt JS: hình lưới và bảng kết quả tính sẵn. assets/luoi-thuc-an.js dùng đúng công thức can_bang()."""
import json

DUONG = ('/luoi-thuc-an/', '/en/food-web/')
# loài: (thức ăn, x, y)
LOAI = {'ran': (['ech', 'chuot'], 140, 52), 'cu': (['chuot', 'se'], 305, 52),
        'ech': (['cc', 'sau'], 68, 190), 'se': (['sau', 'lua'], 372, 190),
        'cc': (['lua', 'co'], 52, 335), 'sau': (['lua'], 165, 335), 'chuot': (['lua'], 272, 335),
        'co': ([], 95, 475), 'lua': ([], 275, 475)}
THU_TU = ['lua', 'co', 'cc', 'sau', 'chuot', 'ech', 'se', 'ran', 'cu']
TEN = {'lua': ('Lúa', 'Rice'), 'co': ('Cỏ', 'Grass'), 'cc': ('Châu chấu', 'Grasshopper'), 'sau': ('Sâu ăn lá', 'Caterpillar'),
       'chuot': ('Chuột', 'Rat'), 'ech': ('Ếch', 'Frog'), 'se': ('Chim sẻ', 'Sparrow'), 'ran': ('Rắn', 'Snake'), 'cu': ('Cú', 'Owl')}
# Bỏ loài nào: (hỏi về loài nào, câu hỏi VI, EN, vì sao VI, EN)
HOI = {
    'lua': ('cu', 'Cú không ăn lúa. Bỏ lúa đi thì cú ra sao?', 'Owls do not eat rice. If the rice goes, what happens to the owls?',
            'Chuột và chim sẻ trong lưới này sống nhờ lúa. Lúa mất, chúng mất theo, cú hết mồi. Cây xanh ở gốc của lưới, nên bỏ gốc thì cả những loài ở trên cao cũng đổ.',
            'The rats and sparrows in this web live on rice. Without it they go, and the owls have no prey. Green plants are the base of the web, so losing the base reaches even the animals at the top.'),
    'co': ('cc', 'Châu chấu ăn cả cỏ lẫn lúa. Bỏ cỏ đi thì châu chấu ra sao?', 'Grasshoppers eat both grass and rice. If the grass goes, what happens to them?',
           'Châu chấu mất một nửa thức ăn nên ít đi, nhưng không mất hẳn vì còn lúa. Loài có nhiều món ăn thì đỡ lao đao hơn.',
           'Grasshoppers lose half their food, so there are fewer of them. They do not vanish, because the rice is still there. A species with more than one food copes better.'),
    'cc': ('ech', 'Ếch ăn châu chấu và sâu. Bỏ châu chấu đi thì ếch ra sao?', 'Frogs eat grasshoppers and caterpillars. If the grasshoppers go, what happens to the frogs?',
           'Ếch mất một món nên ít đi, nhưng còn sâu để ăn. Trong khi đó cỏ không còn bị châu chấu gặm nên mọc nhiều hẳn lên.',
           'Frogs lose one food, so there are fewer of them, but they still have caterpillars. Meanwhile nothing in this web grazes the grass, so it grows much thicker.'),
    'sau': ('se', 'Sâu hại lúa. Bỏ hết sâu đi thì chim sẻ ra sao?', 'Caterpillars damage rice. If they all go, what happens to the sparrows?',
            'Lúa nhiều lên, nhưng chim sẻ và ếch mất một món ăn nên ít đi. Một loài ta coi là có hại vẫn là bữa ăn của loài khác.',
            'There is more rice, but sparrows and frogs lose a food, so there are fewer of them. A species we call a pest is still a meal for others.'),
    'chuot': ('ech', 'Ếch không ăn chuột, chuột cũng không ăn ếch. Bỏ chuột đi thì ếch ra sao?', 'Frogs do not eat rats and rats do not eat frogs. If the rats go, what happens to the frogs?',
              'Rắn mất một món nên ít đi. Ít rắn thì ếch ít bị ăn hơn, nên ếch đông lên. Hai loài không ăn nhau vẫn ảnh hưởng nhau qua một loài thứ ba.',
              'Snakes lose a food, so there are fewer of them. With fewer snakes, fewer frogs are eaten, so the frogs increase. Two species that never eat each other can still affect each other through a third.'),
    'ech': ('cc', 'Trong lưới này chỉ có ếch ăn châu chấu. Bỏ ếch đi thì châu chấu ra sao?', 'In this web only frogs eat grasshoppers. If the frogs go, what happens to the grasshoppers?',
            'Không còn ai ăn châu chấu nên chúng đông lên, cỏ và lúa bị gặm nhiều hơn. Rắn thì ít đi vì mất ếch.',
            'Nothing eats the grasshoppers now, so they increase, and more grass and rice is eaten. Snakes decrease because they have lost the frogs.'),
    'se': ('sau', 'Chim sẻ ăn sâu, cũng ăn cả thóc. Bỏ chim sẻ đi thì sâu ra sao?', 'Sparrows eat caterpillars, and rice grain too. If the sparrows go, what happens to the caterpillars?',
           'Sâu bớt kẻ ăn nên đông lên. Lúa đỡ bị chim ăn nhưng lại bị sâu ăn nhiều hơn, nên cuối cùng không đổi mấy. Đuổi một loài đi chưa chắc đã được lợi như mình tưởng.',
           'Caterpillars have fewer enemies, so they increase. The rice is spared by the birds but eaten more by caterpillars, so in the end it hardly changes. Driving out one species may not bring the gain people expect.'),
    'ran': ('chuot', 'Nhiều người sợ rắn. Bỏ hết rắn đi thì chuột ra sao?', 'Many people fear snakes. If all the snakes go, what happens to the rats?',
            'Chuột bớt kẻ ăn nên đông lên. Ếch cũng đông lên, nên châu chấu ít đi. Con vật mình sợ vẫn có việc của nó trong ruộng.',
            'Rats have fewer enemies, so they increase. Frogs increase too, so there are fewer grasshoppers. An animal we fear still has a job in the field.'),
    'cu': ('lua', 'Cú không đụng tới lúa. Bỏ cú đi thì lúa ra sao?', 'Owls never touch the rice. If the owls go, what happens to the rice?',
           'Chuột và chim sẻ đông lên, chúng ăn nhiều lúa hơn, nên lúa ít đi. Ảnh hưởng đi từ ngọn xuống tới gốc.',
           'Rats and sparrows increase and eat more rice, so there is less of it. The effect travels from the top of the web down to the base.'),
}
MUC = (('mất hẳn', 'gone'), ('ít đi nhiều', 'far fewer'), ('ít đi', 'fewer'), ('gần như cũ', 'about the same'), ('đông lên', 'more'), ('đông lên nhiều', 'many more'))


def muc(v):
    return 0 if v < .02 else 1 if v < .7 else 2 if v < .9 else 3 if v <= 1.1 else 4 if v <= 1.3 else 5


def can_bang(bo):
    """Mức cuối của mỗi loài, 1 = bình thường. Nhiều thức ăn thì tăng, nhiều kẻ ăn thì giảm."""
    L = {k: 0. if k in bo else 1. for k in LOAI}
    for _ in range(3000):
        moi = {}
        for k, (an, *_x) in LOAI.items():
            ke = [x for x in LOAI if k in LOAI[x][0]]
            th = sum(L[x] for x in an) / len(an) if an else 1
            ap = sum(L[x] for x in ke) / len(ke) if ke else 1
            moi[k] = 0 if k in bo or (an and th < .02) else max(0, min(2.2, th ** .8 * (1.9 - .9 * ap if ke else 1)))
        for k in L:
            L[k] += (moi[k] - L[k]) * .05
    return L


M = '#1f2a48'
_v = f'stroke="{M}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"'
_mat = lambda x, y, r=1.8: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{M}"/>'
VE = {
    'lua': f'<g fill="none" stroke="#5d9b3a" stroke-width="3" stroke-linecap="round"><path d="M0 22C0 6-2-6-10-18M0 22C1 8 4-2 12-14M0 22C-4 12-10 6-18 4M0 22C4 14 10 9 18 8"/></g>'
           f'<g fill="#f5b700" stroke="{M}" stroke-width="1.2">' + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="2.6" ry="4.4" transform="rotate({g} {x} {y})"/>' for x, y, g in
           [(-10, -19, -20), (-14, -13, -40), (-6, -12, 20), (-11, -7, -40), (-4, -4, 20), (12, -15, 20), (16, -9, 45), (8, -8, -15), (12, -2, 45)]) + '</g>',
    'co': '<g fill="#8cc152" ' + _v + '><path d="M-20 20C-20 6-18-4-22-12C-12-4-12 8-12 20Z"/><path d="M-8 20C-8 2-5-10-8-22C4-10 2 6 1 20Z"/><path d="M4 20C5 6 10-4 18-12C16 0 13 10 13 20Z"/></g>',
    'cc': f'<g {_v}><path d="M-3 4L5-14L13 16" fill="none" stroke-width="4"/><path d="M-3 4L5-14L13 16" fill="none" stroke="#7fb34a" stroke-width="2"/><path d="M-20-2C-16-9-6-8 20 5C8 11-14 11-20 5Z" fill="#a5d160"/><path d="M-8 9L-11 17M-14 8L-19 16" fill="none"/><path d="M-18-4C-20-12-15-17-9-19M-17-4C-22-10-22-16-20-20" fill="none" stroke-width="1.5"/></g>' + _mat(-15, 0),
    'sau': f'<g fill="#b6da63" {_v}><circle cx="18" cy="8" r="7"/><circle cx="9" cy="2" r="7.5"/><circle cx="-1" cy="0" r="8"/><circle cx="-10" cy="5" r="8"/></g><circle cx="-17" cy="-2" r="8.5" fill="#f2a65a" {_v}/><path d="M-20-10L-23-17M-14-10L-12-17" fill="none" {_v}/>' + _mat(-20, -3) + f'<path d="M-21 2Q-18 4-15 2" fill="none" stroke="{M}" stroke-width="1.5"/>',
    'chuot': f'<path d="M16 10C28 12 26-6 18-8" fill="none" stroke="{M}" stroke-width="5" stroke-linecap="round"/><path d="M16 10C28 12 26-6 18-8" fill="none" stroke="#e9a7a7" stroke-width="2.4" stroke-linecap="round"/><path d="M-24 7C-18-4-8-10 4-10C16-10 20 2 18 13L-14 13C-20 13-24 11-24 7Z" fill="#a99f97" {_v}/><circle cx="-7" cy="-9" r="6" fill="#e9c3bd" {_v}/>' + _mat(-14, 2) + f'<circle cx="-24" cy="7" r="2.2" fill="#e8506e"/><path d="M-9 13v4M8 13v4" {_v}/>',
    'ech': f'<path d="M-20 15C-26 6-18 2-14 6M20 15C26 6 18 2 14 6" fill="#6db33f" {_v}/><path d="M-17 4C-17-8 17-8 17 4C17 18-17 18-17 4Z" fill="#8ccf55" {_v}/><circle cx="-9" cy="-8" r="6" fill="#fff" {_v}/><circle cx="9" cy="-8" r="6" fill="#fff" {_v}/>' + _mat(-9, -8, 2.4) + _mat(9, -8, 2.4) + f'<path d="M-10 5Q0 12 10 5" fill="none" {_v}/>',
    'se': f'<path d="M12 4L25-1L23 8Z" fill="#8a5a33" {_v}/><path d="M-17-6C-15-17 0-17 3-8C12-5 17 2 15 8C10 17-8 17-13 8C-15 4-17 0-17-6Z" fill="#c98f58" {_v}/><path d="M-12 6C-9 14 4 15 9 10C2 10-6 8-12 6Z" fill="#f6e7d3"/><path d="M-2-1C6-2 12 2 14 8C6 10 0 6-2-1Z" fill="#8a5a33" {_v}/><path d="M-16-9L-24-6L-16-4Z" fill="#f5b700" {_v}/>' + _mat(-10, -8) + f'<path d="M-3 14v6M4 14v6" {_v}/>',
    'ran': f'<path d="M20 14C8 22-2 10-10 14C-22 20-24 6-12 4C0 2 10 8 14-2C16-10 6-14-4-12" fill="none" stroke="{M}" stroke-width="11" stroke-linecap="round"/><path d="M20 14C8 22-2 10-10 14C-22 20-24 6-12 4C0 2 10 8 14-2C16-10 6-14-4-12" fill="none" stroke="#7cb98b" stroke-width="7" stroke-linecap="round"/><ellipse cx="-8" cy="-12" rx="9" ry="6.5" fill="#7cb98b" {_v}/><path d="M-17-12h-6m0 0l-3-3m3 3l-3 3" fill="none" stroke="#e8506e" stroke-width="1.6"/>' + _mat(-11, -14),
    'cu': f'<path d="M-16-18L-8-14H8L16-18V4C16 24-16 24-16 4Z" fill="#a9794f" {_v}/><path d="M-9 6C-9 0 9 0 9 6C9 20-9 20-9 6Z" fill="#eed6b4"/><circle cx="-7" cy="-5" r="7" fill="#fff" {_v}/><circle cx="7" cy="-5" r="7" fill="#fff" {_v}/>' + _mat(-7, -5, 3) + _mat(7, -5, 3) + f'<path d="M-3 1h6L0 7Z" fill="#f5b700" {_v}/>',
}

T = ({
    'ten': 'Bỏ một loài khỏi lưới thức ăn', 'mo': 'Lưới thức ăn ruộng lúa có 9 loài. Bỏ một loài ra, đoán loài nào đông lên, loài nào ít đi, rồi xem ảnh hưởng lan đi.',
    'lead': 'Ruộng lúa này có 9 loài ăn lẫn nhau. Bỏ một loài ra rồi xem điều gì xảy ra với những loài còn lại, kể cả loài chẳng liên quan gì tới nó.',
    'nhan': 'Khoảng 10 phút · từ 9 tuổi, ngồi cùng bố mẹ · chưa dạy thử',
    'lab': 'Lưới thức ăn ruộng lúa, 9 loài. Mũi tên đi từ thức ăn tới loài ăn nó.', 'cap': 'Mũi tên đi từ thức ăn tới loài ăn nó.',
    'moi': 'Chạm một loài để bỏ nó ra khỏi ruộng.', 'bo': 'Bỏ {x}', 'doan': 'Đoán trước', 'lua': ['Ít đi hoặc mất', 'Gần như cũ', 'Đông lên'],
    'dung': 'Đúng rồi: {x} {m}.', 'sai': 'Chưa đúng: {x} {m}.', 'da_bo': 'Đang bỏ: {x}', 'len': 'Đông lên: {x}.', 'xuong': 'Ít đi: {x}.', 'mat': 'Mất theo: {x}.', 'cu': 'Gần như cũ: {x}.',
    'tiep': 'Chạm thêm loài khác để bỏ tiếp. Chạm lại loài đã bỏ để đưa nó về.', 've': 'Đưa tất cả về ruộng', 'tat': 'Ruộng trống trơn. Đưa một cây xanh về trước, rồi thử đưa từng con về.',
    'h_thu': 'Thử cùng con', 'thu': ['Có loài nào bỏ ra mà mọi loài khác vẫn y như cũ không? Thử hết 9 loài.', 'Bỏ rắn và cú cùng lúc. Lúa nhiều lên hay ít đi? Lần theo mũi tên để giải thích.', 'Lần theo ngón tay: từ cú tới lúa có mấy đường đi? Đường nào ngắn nhất?', 'Ra sân hoặc bờ ruộng cùng bố mẹ, tìm một con vật và một thứ nó ăn. Đứng nhìn thôi, không bắt.'],
    'h_bang': 'Bỏ loài nào thì sao', 'dau': ['Bỏ ra', 'Đông lên', 'Ít đi hoặc mất', 'Vì sao'], 'khong': 'không có',
    'h_that': 'Ruộng thật khác mô hình này ở đâu',
    'that': ['Kết quả tính theo quy tắc đơn giản tự đặt: nhiều thức ăn thì đông lên, nhiều kẻ ăn thì ít đi. Đây là cách để tập suy luận, không phải số đo ngoài đồng.',
             'Ngoài đời mỗi loài ăn nhiều thứ hơn. Chuột chẳng hạn, không chỉ ăn lúa, nên lúa mất thì chuột chưa chắc mất.',
             'Lưới này chưa vẽ nấm và vi khuẩn. Chúng phân hủy xác cây, xác con vật và trả chất dinh dưỡng về đất.',
             'Còn nước, thời tiết, phân bón, thuốc trừ sâu và con người nữa.'],
    'an': '<strong>An toàn:</strong> gặp rắn thì đứng xa, đừng chạm, gọi người lớn. Không bắt hay cầm con vật nào. Ra bờ ruộng, bờ nước phải có người lớn đi cùng.',
    'h_bai': 'Học tiếp', 'the': ('Bỏ một loài thì sao?', 'Lưới thức ăn ruộng lúa 9 loài. Chạm một loài để bỏ ra, đoán, rồi xem ảnh hưởng lan đi.', 'Mô hình tương tác'), 'h_the': 'Thử trên mô hình',
    'noi': 'Thử trên mô hình',
}, {
    'ten': 'Take one species out of the food web', 'mo': 'A rice-field food web with 9 species. Take one out, guess which increase and which decrease, then watch the effect spread.',
    'lead': 'Nine species in this rice field eat one another. Take one out and see what happens to the rest, even to those that seem to have nothing to do with it.',
    'nhan': 'About 10 minutes · from age 9, with a parent · not yet tried at home',
    'lab': 'Rice-field food web with 9 species. Arrows go from the food to the species that eats it.', 'cap': 'Arrows go from the food to the species that eats it.',
    'moi': 'Tap a species to take it out of the field.', 'bo': 'Remove: {x}', 'doan': 'Guess first', 'lua': ['Fewer or gone', 'About the same', 'More'],
    'dung': 'Right. {X}: {m}.', 'sai': 'Not quite. {X}: {m}.', 'da_bo': 'Removed: {x}', 'len': 'More: {x}.', 'xuong': 'Fewer: {x}.', 'mat': 'Gone as well: {x}.', 'cu': 'About the same: {x}.',
    'tiep': 'Tap another species to remove it too. Tap a removed one to bring it back.', 've': 'Bring them all back', 'tat': 'The field is empty. Bring a green plant back first, then the animals one by one.',
    'h_thu': 'Try it with your child', 'thu': ['Is there any species you can remove while all the others stay the same? Try all nine.', 'Remove the snake and the owl together. Is there more rice or less? Follow the arrows to explain.', 'Trace with a finger: how many paths lead from the owl to the rice? Which is the shortest?', 'In the yard or by a field with a parent, find one animal and one thing it eats. Just look, do not catch it.'],
    'h_bang': 'What happens when each one goes', 'dau': ['Removed', 'More', 'Fewer or gone', 'Why'], 'khong': 'none',
    'h_that': 'How a real rice field differs',
    'that': ['The results follow simple rules we made up: more food means more animals, more enemies means fewer. This is for practising reasoning. It is not field data.',
             'In real life each species eats more things. Rats, for example, do not live on rice alone, so losing the rice may not mean losing the rats.',
             'Fungi and bacteria are not drawn here. They break down dead plants and animals and return nutrients to the soil.',
             'Water, weather, fertiliser, pesticides and people also matter.'],
    'an': '<strong>Safety:</strong> if you meet a snake, keep away, do not touch it, and call an adult. Do not catch or hold any animal. Only go near fields and water with an adult.',
    'h_bai': 'Learn more', 'the': ('What if one species goes?', 'A rice-field food web with 9 species. Tap one to remove it, guess, then watch the effect spread.', 'Interactive model'), 'h_the': 'Try the model',
    'noi': 'Try the model',
})
BAI = ('st-05', 'st-01', 'st-02', 'st-06')


def hinh(en):
    s = ''
    for k, (an, x2, y2) in LOAI.items():
        for m in an:
            x1, y1 = LOAI[m][1:]
            d = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5
            ux, uy = (x2 - x1) / d, (y2 - y1) / d
            a, b, c, f = x1 + ux * 36, y1 + uy * 36, x2 - ux * 40, y2 - uy * 40
            s += (f'<g class="canh" data-tu="{m}" data-den="{k}"><line x1="{a:.0f}" y1="{b:.0f}" x2="{c - ux * 8:.0f}" y2="{f - uy * 8:.0f}"/>'
                  f'<path d="M{c:.1f} {f:.1f}L{c - ux * 12 - uy * 6:.1f} {f - uy * 12 + ux * 6:.1f}L{c - ux * 12 + uy * 6:.1f} {f - uy * 12 - ux * 6:.1f}Z"/></g>')
    for k, (_a, x, y) in LOAI.items():
        s += (f'<g class="loai" data-id="{k}" transform="translate({x} {y})"><circle class="vong-l" r="33"/><g class="ve">{VE[k]}</g>'
              f'<path class="gach" d="M-20-20L20 20M20-20L-20 20"/><g class="dau" transform="translate(30 -17)"><circle r="12"/><path class="m-len" d="M0-7L6 2H-6Z"/><path class="m-xuong" d="M0 7L6-2H-6Z"/></g>'
              f'<text y="-40" text-anchor="middle">{TEN[k][en]}</text></g>')
    return f'<svg viewBox="0 -14 430 535" role="group" aria-label="{T[en]["lab"]}">{s}</svg>'


def than(en, bai):
    """bai: {id: (đường dẫn, tên bài)} các bài đã đăng cùng ngôn ngữ."""
    t = T[en]
    ten = lambda ds: ', '.join(TEN[k][en].lower() for k in ds) or t['khong']
    hang = ''
    for k in THU_TU:
        L = can_bang({k})
        con = [x for x in THU_TU if x != k]
        hang += (f'<tr><th scope="row">{TEN[k][en]}</th><td data-nhan="{t["dau"][1]}">{ten([x for x in con if muc(L[x]) > 3])}</td>'
                 f'<td data-nhan="{t["dau"][2]}">{ten([x for x in con if muc(L[x]) < 3])}</td><td data-nhan="{t["dau"][3]}">{HOI[k][3 + en]}</td></tr>')
    dl = json.dumps({'an': {k: v[0] for k, v in LOAI.items()}, 'thu_tu': THU_TU, 'ten': {k: v[en] for k, v in TEN.items()},
                     'hoi': {k: [v[0], v[1 + en], v[3 + en]] for k, v in HOI.items()}, 'muc': [m[en] for m in MUC],
                     'chu': {k: t[k] for k in ('bo', 'dung', 'sai', 'da_bo', 'len', 'xuong', 'mat', 'cu', 'tiep', 'tat')}}, ensure_ascii=False).replace('<', '\\u003c')
    li = lambda ds: ''.join(f'<li>{x}</li>' for x in ds)
    return f'''<h1>{t["ten"]}</h1><p class="lead">{t["lead"]}</p><p class="small muted">{t["nhan"]}</p>
<div id="luoi-an"><figure class="hinh-luoi">{hinh(en)}<figcaption class="small muted">{t["cap"]}</figcaption></figure>
<div class="card phieu-luoi co-js-moi" id="phieu" hidden><p id="moi"><strong>{t["moi"]}</strong></p>
<div id="hoi" hidden><h2 id="hoi-ten"></h2><p id="hoi-cau"></p><p class="small muted">{t["doan"]}</p><div class="chon-doan">{"".join(f'<button type="button" class="btn" data-doan="{i}">{x}</button>' for i, x in enumerate(t["lua"]))}</div></div>
<div id="kq" hidden><h2 id="kq-ten"></h2><p id="kq-doan" role="status"></p><p id="kq-vi"></p><ul id="kq-ds"></ul><p class="small muted" id="kq-tiep"></p><button type="button" class="btn" id="ve-het">{t["ve"]}</button></div></div></div>
<h2>{t["h_thu"]}</h2><ol>{li(t["thu"])}</ol><div class="box o-an-toan"><p>{t["an"]}</p></div>
<details class="bang-luoi" id="bang"><summary>{t["h_bang"]}</summary><table><thead><tr>{"".join(f"<th>{x}</th>" for x in t["dau"])}</tr></thead><tbody>{hang}</tbody></table></details>
<h2>{t["h_that"]}</h2><ul>{li(t["that"])}</ul>
<h2>{t["h_bai"]}</h2><ul>{"".join(f'<li><a href="{bai[b][0]}">{bai[b][1]}</a></li>' for b in BAI if b in bai)}</ul>
<script type="application/json" id="du-lieu">{dl}</script><script src="/assets/luoi-thuc-an.js" defer></script>'''


def the(en):
    a, b, c = T[en]['the']
    return f'<a class="card" href="{DUONG[en]}"><strong>{a}</strong><span class="small muted">{b}</span></a>'


def noi(en):
    a, b, _c = T[en]['the']
    return f'<aside class="box no-print"><strong>{T[en]["noi"]}:</strong> <a href="{DUONG[en]}">{a}</a> {b}</aside>'
