"""Promo kits: Facebook post image (1080x1350) + caption + pinned comment, and a Pinterest pin (1000x1500) per freebie.
Writes extras/promo/<key>/ and extras/promo/PROMO-KITS.md. Follows the no-engagement-bait rules."""
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageOps

H = "/home/claude/hangad/"
O = H + "extras/promo/"
SITE = "https://hangad-site.pages.dev"
PAPER, INK, MUTED = (246, 244, 240), (22, 22, 22), (107, 101, 92)


def font(n, s, st=None):
    f = ImageFont.truetype(H + n, s)
    if st:
        f.set_variation_by_name(st)
    return f


def mark(d, cx, cy, r, ink):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=ink, width=2)
    d.text((cx, cy - 2), "hangad", font=font("CormorantGaramond[wght].ttf", int(r * 0.62), "Medium"), fill=ink, anchor="mm")


def collage(paths, title, sub, out):
    """1080x1350: title band + 2x2 grid of items."""
    im = Image.new("RGB", (1080, 1350), PAPER)
    d = ImageDraw.Draw(im)
    d.text((540, 70), "LIBRENG DOWNLOAD", font=font("Inter.ttf", 26, "SemiBold"), fill=MUTED, anchor="mm")
    d.text((540, 135), title, font=font("Lora.ttf", 60, "Medium"), fill=INK, anchor="mm")
    d.text((540, 200), sub, font=font("Lora-Italic.ttf", 30, "Italic"), fill=MUTED, anchor="mm")
    cw, ch, gy = 392, 490, 245
    gx = (1080 - 2 * cw - 40) // 2
    for i, p in enumerate(paths[:4]):
        t = Image.open(p).convert("RGB")
        t = ImageOps.fit(t, (cw, ch), Image.LANCZOS, centering=(0.5, 0.5))
        x = gx + (i % 2) * (cw + 40)
        y = gy + (i // 2) * (ch + 22)
        im.paste(t, (x, y))
        d.rectangle((x, y, x + cw - 1, y + ch - 1), outline=(221, 216, 208), width=2)
    mark(d, 540, 1290, 30, MUTED)
    d.text((140, 1290), "facebook.com/HangadPoetry", font=font("Inter.ttf", 22, "Medium"), fill=MUTED, anchor="lm")
    d.text((940, 1290), "hangad-site.pages.dev", font=font("Inter.ttf", 22, "Medium"), fill=MUTED, anchor="rm")
    im.save(out)


def pin(src, title, sub, url_path, out):
    im = Image.new("RGB", (1000, 1500), PAPER)
    t = Image.open(src).convert("RGB")
    t = ImageOps.fit(t, (760, 950), Image.LANCZOS, centering=(0.5, 0.5))
    im.paste(t, (120, 40))
    d = ImageDraw.Draw(im)
    d.text((500, 1065), "LIBRENG DOWNLOAD", font=font("Inter.ttf", 24, "SemiBold"), fill=MUTED, anchor="mm")
    tf = font("Lora.ttf", 62, "Medium")
    while d.textlength(title, font=tf) > 900:
        tf = font("Lora.ttf", tf.size - 4, "Medium")
    d.text((500, 1160), title, font=tf, fill=INK, anchor="mm")
    d.text((500, 1235), sub, font=font("Lora-Italic.ttf", 30, "Italic"), fill=MUTED, anchor="mm")
    d.text((500, 1330), "hangad-site.pages.dev" + url_path, font=font("Inter.ttf", 26, "SemiBold"), fill=INK, anchor="mm")
    mark(d, 500, 1430, 30, MUTED)
    im.save(out)


S = json.load(open(H + "sets.json"))


def cards(k, ids):
    return [f"{H}out/{k}/hangad-{k}-{i}.png" for i in ids]


KITS = [
    ("pasko", "Pasko Cards", "na may maikling tula", cards("pasko", ["nanay", "malayo", "ate", "kaibigan"]),
     "PASKO CARDS PARA SA MGA MAHAL MO | Libreng card na may maikling tula ngayong Pasko. 🎄",
     "Minsan, mahirap hanapin ang tamang salita para kay Nanay, kay Ate, o sa kaibigang malayo. Kaya gumawa kami ng 12 Pasko card na may maikling tula, at puwede mo pang ilagay ang pangalan nila bago i-download.",
     "#TagalogPoetry #Pasko #ChristmasCards",
     "Dito mo makukuha ang lahat ng card, libre at walang sign-up: {url}",
     "Sino ang unang taong naiisip mo kapag naririnig mo ang salitang Pasko?"),
    ("bagong-taon", "Bagong Taon Cards", "para salubungin ang 2027", cards("bagong-taon", ["nanay", "malayo", "single-mom", "sarili"]),
     "BAGONG TAON CARDS 2027 | Libreng card para sa mga kasama mong sasalubong sa bagong taon. 🎆",
     "Para kay Nanay at Tatay, sa nasa malayo, sa single mom na kinaya ang taon, at sa sarili mong nakaligtas. 12 card na may maikling tula, at puwede mong ilagay ang pangalan nila.",
     "#TagalogPoetry #BagongTaon #NewYear2027",
     "Libre ang lahat ng card dito: {url}",
     "Ano ang isang bagay na gusto mong iwan sa lumang taon?"),
    ("kaarawan", "Birthday Cards", "para sa mga taong mahalaga sa'yo", cards("kaarawan", ["nanay", "ate", "kaibigan", "sarili"]),
     "BIRTHDAY CARDS NA MAY TULA | Libreng birthday card para kay Nanay, Ate, Kuya, kaibigan, at iba pa. 🎂",
     "May kaarawan ba sa pamilya mo ngayong buwan? 16 birthday card na may maikling tula, mula kay Nanay hanggang sa kumare mo, at may isa para sa sarili mo. Puwede mong ilagay ang pangalan nila.",
     "#TagalogPoetry #HappyBirthday #Kaarawan",
     "Kunin ang card dito, libre: {url}",
     "Ano ang pinakamagandang regalong natanggap mo na hindi nabibili?"),
    ("pakikiramay", "Pakikiramay Cards", "kapag hindi mo alam ang sasabihin", cards("pakikiramay", ["nanay", "tatay", "kaibigan", "nagluluksa"]),
     "PAKIKIRAMAY CARDS | Tahimik na mga salita para sa taong nagluluksa. 🕊️",
     "Kapag may namatayan ang kaibigan mo, madalas hindi natin alam ang sasabihin. Gumawa kami ng 6 na card na may maikling tula, para sa nawalan ng nanay, tatay, asawa, anak, o kaibigan.",
     "#TagalogPoetry #Pakikiramay #Condolence",
     "Narito ang mga card, libre: {url}",
     "Ano ang pinakanakatulong na sinabi sa'yo noong panahon ng pagluluksa mo?"),
    ("paalis", "Paalis Cards", "para sa mahal mong aalis papuntang abroad", cards("paalis", ["nanay", "tatay", "asawa", "kaibigan"]),
     "PAALIS CARDS PARA SA OFW | Isang huling yakap sa salita bago lumipad. ✈️",
     "Para sa mahal mong babalik o aalis papuntang abroad pagkatapos ng Pasko: para kay Nanay, Tatay, sa asawa, anak, kapatid, o kaibigan. 6 na card na may maikling tula.",
     "#TagalogPoetry #OFW #IngatKa",
     "Libre ang mga card dito: {url}",
     "Ano ang huling sinabi mo sa mahal mong umalis papuntang abroad?"),
    ("puso", "Valentine's Cards", "hindi lang para sa jowa", cards("puso", ["nanay", "asawa", "kaibigan", "mahal"]),
     "VALENTINE'S CARDS SA TAGALOG | Para kay Nanay, Tatay, sa kaibigan, sa anak, at sa sarili. 💌",
     "Ang Araw ng mga Puso ay hindi lang para sa magkasintahan. 8 card na may maikling tula para sa lahat ng mahal mo, at may isa para sa sarili mo.",
     "#TagalogPoetry #ValentinesDay #ArawNgMgaPuso",
     "Kunin dito, libre: {url}",
     "Sino ang una mong Valentine noong bata ka pa?"),
    ("hugot-lines", "Hugot Lines", "mula sa mga tula ng Hangad", [H + "out/wallpapers/hangad-wallpaper-doble-ka-pa-nga.png", H + "out/light/wallpapers/hangad-wallpaper-sapat-ako-light.png", H + "out/wallpapers/hangad-wallpaper-ikaw-pa-rin.png", H + "out/light/wallpapers/hangad-wallpaper-anak-din-siya-light.png"],
     "HUGOT LINES MULA SA HANGAD | Lahat ng paboritong linya, nasa isang lugar na. 💬",
     "Higit 60 hugot lines mula sa mga tula ng Hangad, tungkol sa pamilya, pag-ibig, kaibigan, breadwinner, at sa sarili. Isang pindot lang para kopyahin at gamitin sa caption mo.",
     "#TagalogPoetry #HugotLines #TagalogQuotes",
     "Narito ang lahat ng hugot lines: {url}",
     "Aling linya mula sa Hangad ang hindi mo makalimutan?"),
    ("kalendaryo-2027", "2027 Calendar", "isang linya ng pag-asa bawat buwan", [H + "out/calendar/hangad-2027-01-enero.png", H + "out/light/calendar/hangad-2027-05-mayo-light.png", H + "out/calendar/hangad-2027-06-hunyo.png", H + "out/light/calendar/hangad-2027-12-disyembre-light.png"],
     "2027 CALENDAR PARA SA PHONE MO | Libreng lock screen calendar na may linya ng pag-asa. 📅",
     "Isang wallpaper bawat buwan ng 2027, madilim o maliwanag, may kasamang maikling linya na paalala sa'yo. May A4 wall calendar din kung gusto mong i-print.",
     "#TagalogPoetry #2027Calendar #Wallpaper",
     "Libre ang lahat ng buwan dito: {url}",
     "Ano ang isang bagay na gusto mong maalala tuwing bubuksan mo ang phone mo sa 2027?"),
    ("panalangin", "Panalangin sa Gabi", "30 maikling dasal bago matulog", [H + "out/panalangin-cover.png", H + "out/light/wallpapers/hangad-wallpaper-hindi-ka-nahuhuli-light.png", H + "out/wallpapers/hangad-wallpaper-kaya-mo-to-breadwinner.png", H + "out/light/wallpapers/hangad-wallpaper-binawi-ko-ang-sarili-ko-light.png"],
     "PANALANGIN SA GABI | 30 maikling dasal bago matulog, libreng PDF. 🙏",
     "Para sa pagod, sa nag-aalala, sa nagpapasalamat, at sa may pinagdadaanan. Isang maikling dasal para sa bawat gabi ng buwan, madaling basahin sa phone.",
     "#TagalogPoetry #Panalangin #DasalBagoMatulog",
     "I-download ang PDF dito, libre: {url}",
     "Ano ang laging huling sinasabi mo sa dasal mo bago matulog?"),
]


def main():
    os.makedirs(O, exist_ok=True)
    md = ["# Hangad promo kits (made Dec 1, 2026)\n",
          "For each freebie: a post image (1080x1350), a caption, a pinned comment with the link, and a Pinterest pin (1000x1500).",
          "Posting tip: keep the post itself a normal image post, and put the site link only in the pinned comment (posts with outside links usually reach fewer people).",
          "Rules followed: no share/tag/comment/follow requests, one genuine question in the pinned comment, no reaction voting.\n"]
    for key, title, sub, imgs, line1, hook, tags, link, question in KITS:
        if not all(os.path.exists(p) for p in imgs):
            print("skip", key)
            continue
        d = O + key + "/"
        os.makedirs(d, exist_ok=True)
        collage(imgs, title, sub, d + f"fb-post-{key}.png")
        pin(imgs[0], title, sub, f"/{key}/", d + f"pinterest-pin-{key}.png")
        url = f"{SITE}/{key}/"
        cap = f"{line1}\n\n{hook}\n\n{tags}"
        com = f"{link.format(url=url)}\n\n{question} Gusto kong mabasa ang sagot mo."
        open(d + "caption.txt", "w").write(cap + "\n")
        open(d + "pinned-comment.txt", "w").write(com + "\n")
        pin_desc = f"{title}: {sub}. Libreng download mula sa Hangad, mga orihinal na tulang Tagalog. {url}"
        open(d + "pinterest.txt", "w").write(f"Title: {title} | Hangad\nLink: {url}\nDescription: {pin_desc}\n")
        md += [f"## {title}", f"Folder: {key}/  ·  Link: {url}", "", "Caption:", "```", cap, "```", "Pinned comment:", "```", com, "```", ""]
    open(O + "PROMO-KITS.md", "w").write("\n".join(md))
    print("ok")


if __name__ == "__main__":
    main()
