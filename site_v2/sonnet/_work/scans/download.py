import os, urllib.request

items = [
    ("ex_01.svg", "https://static.tildacdn.com/tild3435-3135-4430-b066-363862386437/01.svg"),
    ("ex_02.svg", "https://static.tildacdn.com/tild3835-3463-4231-b966-326630393564/02.svg"),
    ("ex_03.svg", "https://static.tildacdn.com/tild3361-6132-4632-b364-343239343232/03.svg"),
    ("ex_04.svg", "https://static.tildacdn.com/tild6632-6130-4531-b231-616239353633/04.svg"),
    ("ex_05.svg", "https://static.tildacdn.com/tild3562-3763-4562-b063-333234643736/05.svg"),
    ("ex_16.svg", "https://static.tildacdn.com/tild6534-3432-4536-a430-336330366330/16.svg"),
    ("ex_17.svg", "https://static.tildacdn.com/tild3664-3264-4861-b365-616133623436/17.svg"),
    ("ex_18.svg", "https://static.tildacdn.com/tild6336-6563-4937-b966-333966633436/18.svg"),
    ("ex_19.svg", "https://static.tildacdn.com/tild6634-6435-4235-b733-306462383562/19.svg"),
    ("ex_20.svg", "https://static.tildacdn.com/tild3431-6366-4436-a163-396565303734/20.svg"),
    ("ex_21.svg", "https://static.tildacdn.com/tild6565-6165-4065-b666-363664663939/21.svg"),
    ("ex_23.svg", "https://static.tildacdn.com/tild6430-3137-4665-b161-373638656263/23.svg"),
    ("ex_25cmp.jpg", "https://static.tildacdn.com/tild3635-3437-4333-b066-373638333762/25cmp.jpg"),
    ("ex_26cmp.jpg", "https://static.tildacdn.com/tild6162-3266-4530-b932-356463393061/26cmp.jpg"),
    ("ex_46cmp.jpg", "https://static.tildacdn.com/tild3336-6662-4835-a437-333738343931/46cmp.jpg"),
    ("ex_47cmp.jpg", "https://static.tildacdn.com/tild3939-3331-4333-a130-373333336632/47cmp.jpg"),
    ("ex_48cmp.jpg", "https://static.tildacdn.com/tild6266-3264-4061-a634-373431316639/48cmp.jpg"),
    ("ex_49cmp.jpg", "https://static.tildacdn.com/tild3238-6136-4339-a336-616535623332/49cmp.jpg"),
    ("ex_54cmp.jpg", "https://static.tildacdn.com/tild3339-6430-4234-b363-646238333333/54cmp.jpg"),
    ("ex_56cmp.jpg", "https://static.tildacdn.com/tild6565-6637-4431-b063-306461313336/56cmp.jpg"),
    ("ex_57cmp.jpg", "https://static.tildacdn.com/tild3138-3465-4631-a430-346361666630/57cmp.jpg"),
    ("ex_63cmp.jpg", "https://static.tildacdn.com/tild6263-6333-4233-a135-653739353235/63cmp.jpg"),
    ("ex_65cmp.jpg", "https://static.tildacdn.com/tild3139-3236-4135-a364-303835363665/65cmp.jpg"),
    ("doc_exp_reestr.jpg", "https://static.tildacdn.com/tild6163-6638-4261-a362-623563346235/reestr-minust.jpg"),
    ("doc_exp_audapad.jpg", "https://static.tildacdn.com/tild6334-3836-4639-b732-333361626635/cert-audapad.jpg"),
    ("doc_exp_obst.jpg", "https://static.tildacdn.com/tild6639-3664-4430-a433-393466653632/obstoyatelstva-dtp.jpg"),
    ("doc_exp_teh.jpg", "https://static.tildacdn.com/tild6431-3636-4532-b064-313263363932/tehnicheskoe-sostoya.jpg"),
    ("doc_exp_tras.jpg", "https://static.tildacdn.com/tild3361-3830-4463-b766-646665316531/trasologiya.jpg"),
    ("doc_exp_stoim.jpg", "https://static.tildacdn.com/tild3133-6530-4763-b732-653563373361/expertiza-stoimosti-.jpg"),
    ("doc_exp_kach.jpg", "https://static.tildacdn.com/tild6466-3536-4565-a466-383063393365/expertiza-kachestva-.jpg"),
    ("doc_exp_video.jpg", "https://static.tildacdn.com/tild3933-3164-4264-b736-303866316631/issledovanie-foto-vi.jpg"),
    ("doc_exp_lkp.jpg", "https://static.tildacdn.com/tild6637-3536-4561-b834-643065373964/issledovanie-lkp.jpg"),
    ("doc_exp_dipl1.jpg", "https://static.tildacdn.com/tild6535-6331-4531-b861-653838323066/diplomy-kanushin.jpg"),
    ("doc_exp_dipl2.jpg", "https://static.tildacdn.com/tild3839-6264-4736-a163-333763636433/diplom-kanushin.jpg"),
    ("doc_oc_attestat.jpg", "https://static.tildacdn.com/tild6165-3230-4532-a338-313534303561/attestat-ocenka.jpg"),
    ("doc_oc_sro.jpg", "https://static.tildacdn.com/tild3163-6137-4362-a339-636566323237/sro-ocenka.jpg"),
    ("doc_oc_sud.jpg", "https://static.tildacdn.com/tild3863-3631-4866-a334-303166663064/ocenochnaya-expertiz.jpg"),
    ("doc_oc_dipl1.jpg", "https://static.tildacdn.com/tild6434-3464-4061-b230-333339393332/diplomy-gorobec.jpg"),
    ("doc_oc_dipl2.jpg", "https://static.tildacdn.com/tild6362-3135-4034-a234-346362383637/diplom-gorobec.jpg"),
    ("doc_oc_polis10.jpg", "https://static.tildacdn.com/tild3961-3566-4637-b735-633466393039/strahovka-kv-techno.jpg"),
    ("doc_oc_polis1.jpg", "https://static.tildacdn.com/tild3532-3937-4137-a635-333439333364/strahovka-ocenshik.jpg"),
]

base = os.path.dirname(os.path.abspath(__file__))
for name, url in items:
    path = os.path.join(base, name)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        continue
    urllib.request.urlretrieve(url, path)
    print("ok", name, os.path.getsize(path))
