#!/usr/bin/env python3
"""Bangun katalog AI Skill Library dari audit CSV (+ klasifikasi CSV bila ada).

Pemakaian (satu perintah, dari folder repo ai-skill-library):
    python3 tools/build_catalog.py [--audit PATH] [--klasifikasi PATH]

Default audit: ../../your_files/skill-library-github/audit-skill-pc.csv
(relatif terhadap repo ini di workspace Muse; di PC sesuaikan --audit).
Klasifikasi final dicari di folder yang sama dengan audit
(klasifikasi-skill.csv, kolom fleksibel: nama/slug + kategori/category
+ subkategori/subcategory). Bila belum ada, kategori sementara diturunkan
dari sumber/grup + peta nama, dan statusnya dicatat di data/skills.json
lewat field category_source="sementara".
Output: data/skills.json, KATALOG.md, manifest.csv, index.html
(data tertanam, bisa dibuka offline file://).
"""
import argparse, csv, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OWNER = "NubiOmega-Lab"

# Kategori sementara berdasarkan sumber (dipakai hanya bila klasifikasi
# final dari agent dokumentasi belum tersedia).
SOURCE_CATEGORY = {
    "Kantor YT (milik Nuvio, tanpa lock)": "YouTube & Produksi Konten",
    "addyosmani/web-quality-skills": "Kualitas, Testing & Keamanan",
    "greensock/gsap-skills": "Animasi & Motion",
    "remotion-dev/skills": "Video & Media",
    "nextlevelbuilder/ui-ux-pro-max-skill": "Desain, UI & UX",
    "obra/superpowers": "Pengembangan Perangkat Lunak",
    "thedotmack/claude-mem": "Produktivitas & Memori Agent",
    "blader/humanizer": "Penulisan & Konten",
    "pbakaus/impeccable": "Desain, UI & UX",
}
# anthropics/skills isinya campuran; petakan per nama.
NAME_CATEGORY = {
    "algorithmic-art": "Desain, UI & UX", "brand-guidelines": "Desain, UI & UX",
    "canvas-design": "Desain, UI & UX", "frontend-design": "Desain, UI & UX",
    "theme-factory": "Desain, UI & UX",
    "claude-api": "Pengembangan Perangkat Lunak",
    "mcp-builder": "Pengembangan Perangkat Lunak",
    "web-artifacts-builder": "Pengembangan Perangkat Lunak",
    "skill-creator": "Pengembangan Agent & Skill",
    "template-skill": "Pengembangan Agent & Skill",
    "webapp-testing": "Kualitas, Testing & Keamanan",
    "doc-coauthoring": "Penulisan & Konten",
    "internal-comms": "Penulisan & Konten",
    "docx": "Dokumen & Office", "pdf": "Dokumen & Office",
    "pptx": "Dokumen & Office", "xlsx": "Dokumen & Office",
    "slack-gif-creator": "Video & Media",
    "discernment-nudge": "Produktivitas & Memori Agent",
}


def load_classification(path):
    """Baca klasifikasi final bila ada. Return {nama: (kategori, sub)}."""
    if not path or not pathlib.Path(path).exists():
        return {}
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            low = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
            name = low.get("nama") or low.get("slug") or low.get("name") or ""
            cat = low.get("kategori") or low.get("category") or low.get("kategori_penggunaan") or ""
            sub = low.get("subkategori") or low.get("subcategory") or ""
            if name and cat:
                out[name] = (cat, sub)
    return out


def main():
    ap = argparse.ArgumentParser()
    default_audit = ROOT.parent.parent / "your_files" / "skill-library-github" / "audit-skill-pc.csv"
    ap.add_argument("--audit", default=str(default_audit))
    ap.add_argument("--klasifikasi", default=None,
                    help="default: klasifikasi-skill.csv di folder audit")
    args = ap.parse_args()
    audit = pathlib.Path(args.audit)
    if not audit.exists():
        sys.exit(f"Audit CSV tidak ditemukan: {audit} (pakai --audit PATH)")
    klas_path = pathlib.Path(args.klasifikasi) if args.klasifikasi else audit.parent / "klasifikasi-skill.csv"
    klas = load_classification(klas_path)
    desk_path = ROOT / "data" / "deskripsi-id.json"
    desk_id = json.loads(desk_path.read_text(encoding="utf-8")) if desk_path.exists() else {}

    skills = []
    with open(audit, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            name = r["nama"].strip()
            slug = name
            source = r["sumber"].strip()
            is_own = "milik Nuvio" in source
            if name in klas:
                category, subcategory = klas[name]
                cat_source = "final"
            else:
                category = NAME_CATEGORY.get(name) or SOURCE_CATEGORY.get(source, "Lainnya")
                subcategory, cat_source = "", "sementara"
            skills.append({
                "name": name, "slug": slug, "repo": f"skill-{slug}",
                "repo_url": f"https://github.com/{OWNER}/skill-{slug}",
                "description": desk_id.get(name, (r.get("fm_description") or "").strip()),
                "description_original": (r.get("fm_description") or "").strip(),
                "category": category, "subcategory": subcategory,
                "category_source": cat_source,
                "license": r["lisensi"].strip(),
                "publish_status": r["status_publish"].strip(),
                "source_repo": "Kantor YT (milik Nuvio)" if is_own else source,
                # URL GitHub hanya bila sumber berbentuk owner/repo;
                # sumber non-GitHub (mis. file kiriman) tanpa tautan.
                "source_url": (f"https://github.com/{source}"
                               if not is_own and "/" in source
                               and " " not in source else ""),
                "source_commit": (r.get("commit_sumber") or "").strip(),
                "group": r["grup"].strip(),
                "files": int(r["jumlah_file"] or 0),
                "bytes": int(r["bytes"] or 0),
            })
    skills.sort(key=lambda s: (s["category"].lower(), s["name"]))
    final = sum(1 for s in skills if s["category_source"] == "final")

    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "skills.json").write_text(
        json.dumps(skills, ensure_ascii=False, indent=1), encoding="utf-8")

    with open(ROOT / "manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kategori", "nama", "slug", "repo_url", "sumber", "commit",
                    "lisensi", "status", "jumlah_file", "ukuran_bytes"])
        for s in skills:
            w.writerow([s["category"], s["name"], s["slug"], s["repo_url"],
                        s["source_repo"], s["source_commit"], s["license"],
                        s["publish_status"], s["files"], s["bytes"]])

    cats = {}
    for s in skills:
        cats.setdefault(s["category"], []).append(s)
    lines = ["# Katalog AI Skill Library", "",
             "**Nuvio Azka - Davians** — satu repository privat per skill, "
             "terkelompok berdasarkan kategori penggunaan.", "",
             f"Total **{len(skills)} skill** dalam **{len(cats)} kategori**.", ""]
    for cat in sorted(cats, key=str.lower):
        lines += [f"## {cat} ({len(cats[cat])})", ""]
        for s in cats[cat]:
            src = (f"[{s['source_repo']}]({s['source_url']})" if s["source_url"]
                   else s["source_repo"])
            desc = s["description"].replace("\n", " ")
            if len(desc) > 220:
                desc = desc[:217] + "…"
            lines.append(f"- **[{s['name']}]({s['repo_url']})** — {desc} "
                         f"· Lisensi: {s['license']} · Sumber: {src}")
        lines.append("")
    (ROOT / "KATALOG.md").write_text("\n".join(lines), encoding="utf-8")

    template = (ROOT / "tools" / "index.template.html").read_text(encoding="utf-8")
    data = json.dumps(skills, ensure_ascii=False).replace("</", "<\\/")
    (ROOT / "index.html").write_text(
        template.replace("/*__SKILLS_JSON__*/[]", data), encoding="utf-8")

    print(f"OK: {len(skills)} skill, {len(cats)} kategori, "
          f"klasifikasi final {final}/{len(skills)}"
          + ("" if final == len(skills) else " (sisanya sementara dari sumber/grup)"))


if __name__ == "__main__":
    main()
