"""Testes do kit.

  python3 -m unittest discover -s testes            rápido, sem o Bloodshot
  MOTOR=/pasta python3 -m unittest discover -s testes   inclui os três defeitos plantados no filme
"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FERR = RAIZ / "ferramentas"
EX = RAIZ / "exemplos/ceu-azul"
sys.path.insert(0, str(FERR))
import batidas as B
import montar as M
import conferir as C
import rascunho as R


def motor_pronto():
    p = Path(os.environ.get("MOTOR", Path.home() / ".local/share/filme-3d-em-codigo")).expanduser()
    return (p / "bloodshot/scripts/bloodshot").exists() or (p / "scripts/bloodshot").exists()


class Batidas(unittest.TestCase):
    def test_srt_vira_palavras_com_tempo(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "a.srt"
            f.write_text("1\n00:00:01,000 --> 00:00:03,000\nOlá mundo novo.\n", encoding="utf-8")
            ws = B.palavras(f)
        self.assertEqual([w[0] for w in ws], ["Olá", "mundo", "novo."])
        self.assertAlmostEqual(ws[0][1], 1.0); self.assertAlmostEqual(ws[-1][2], 3.0, places=2)

    def test_cenas_cobrem_tudo_sem_buraco(self):
        d = B.monta(B.palavras(EX / "palavras.json"), None, "x")
        self.assertEqual(d["cenas"][0]["ini"], 0)
        for a, b in zip(d["cenas"], d["cenas"][1:]):
            self.assertEqual(a["fim"], b["ini"])

    def test_roteiro_corrige_o_que_o_whisper_errou(self):
        ws = [["essa", 0, 1], ["luz", 1, 2], ["entrou", 2, 3]]
        self.assertEqual(B.com_roteiro(ws, "essa luz entra"), [["essa", 0, 1], ["luz", 1, 2], ["entra", 2, 3]])

    def test_sem_legenda_os_tempos_ficam_perto(self):
        texto = (EX / "roteiro.txt").read_text(encoding="utf-8")
        real = B.com_roteiro(B.palavras(EX / "palavras.json"), texto)
        est = B.pelas_pausas(EX / "narracao.wav", texto)
        self.assertEqual([w[0] for w in est], [w[0] for w in real])
        self.assertTrue(all(a[1] <= b[1] + 1e-6 for a, b in zip(est, est[1:])))
        erros = sorted(abs(a[1] - b[1]) for a, b in zip(real, est))
        self.assertLess(erros[len(erros) // 2], 0.4)

    def test_fala_emendada_nao_trava(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "tom.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=300:d=6", str(f)], check=True)
            ws = B.pelas_pausas(f, "Primeira frase aqui. Segunda frase aqui.")
        self.assertEqual(len(ws), 6); self.assertAlmostEqual(ws[-1][2], 6.0, delta=0.1)

    def test_gravacao_baixa_e_numero_com_ponto(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "baixo.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(EX / "narracao.wav"), "-af", "volume=-40dB", "-c:a", "pcm_s24le", str(f)], check=True)
            ws = B.pelas_pausas(f, (EX / "roteiro.txt").read_text(encoding="utf-8"))
            pi = B.pelas_pausas(f, "O valor é 3.14 mesmo. Fim da conta.")
        self.assertTrue(all(w[1] <= w[2] + 1e-6 for w in ws)); self.assertTrue(all(a[1] <= b[1] + 1e-6 for a, b in zip(ws, ws[1:])))
        self.assertIn("3.14", [w[0] for w in pi])

    def test_roteiro_vazio_explica_o_que_fazer(self):
        for vazio in ("", " \n ", "..."):
            with self.assertRaises(SystemExit):
                B.pelas_pausas(EX / "narracao.wav", vazio)

    def test_texto_direto_barra_so_chamada_de_verdade(self):
        self.assertEqual(R.texto_direto("    stage.type_line(v, 1.0)\n"), "type_line")
        self.assertIsNone(R.texto_direto("    // usar linha no lugar de type_line(x)\n    /* draw_text(\n) */\n    linha(f, \"type_line(\")\n"))
        for c in sorted((EX / "cenas").glob("*.blood")):
            self.assertIsNone(R.texto_direto(c.read_text(encoding="utf-8")), c.name)

    def test_objeto_entra_na_palavra(self):
        c = {"id": "c01", "ini": 10.0, "fala": "o azul bate", "palavras": [["o", 10, 10.2], ["azul", 10.5, 11], ["bate", 11, 12]]}
        self.assertEqual(B.tempo_de(c, "azul"), 0.5)
        c["palavras"].append(["azul", 13, 14])
        self.assertEqual(B.tempo_de(c, "azul#2"), 3.0)
        with self.assertRaises(SystemExit):
            B.tempo_de(c, "verde")

    def test_mapa_do_exemplo_passa(self):
        self.assertEqual(B.conferir(json.loads((EX / "batidas.json").read_text(encoding="utf-8")), EX), [])

    def test_mapa_acusa_desenho_que_nao_existe_e_fora_da_tela(self):
        d = json.loads((EX / "batidas.json").read_text(encoding="utf-8"))
        d["cenas"][0]["objetos"][0]["svg"] = "arte/nada.svg"
        d["cenas"][1]["objetos"][-1].update(x=1200)
        r = " ".join(B.conferir(d, EX))
        self.assertIn("não existe", r); self.assertIn("fora da tela", r)


class Montar(unittest.TestCase):
    def test_svg_com_texto_e_recusado(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "a.svg"
            f.write_text('<svg viewBox="0 0 10 10"><text>oi</text></svg>')
            with self.assertRaises(SystemExit):
                M.le_svg(f)

    def test_cena_editada_e_reconhecida(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "cena.blood"
            f.write_text(M.SELO + M.selo("corpo\n") + "\ncorpo\n", encoding="utf-8")
            self.assertFalse(M.editada(f))
            f.write_text(f.read_text(encoding="utf-8") + "mais uma linha\n", encoding="utf-8")
            self.assertTrue(M.editada(f))

    def test_legenda_curta_e_em_ordem(self):
        ls = M.linhas_legenda(B.palavras(EX / "palavras.json"))
        self.assertTrue(all(len(l[0]) <= 50 for l in ls))
        self.assertTrue(all(a[2] <= b[1] + 1e-6 for a, b in zip(ls, ls[1:])))

    def test_legenda_nao_termina_em_palavra_pendurada(self):
        ws = [[w, i, i + 1] for i, w in enumerate("elas dão as mãos e formam uma grade bonita e cheia de espaços vazios.".split())]
        ls = M.linhas_legenda(ws, 40)
        self.assertEqual(" ".join(l[0] for l in ls), " ".join(w[0] for w in ws))
        for l in ls[:-1]:
            self.assertNotIn(l[0].split()[-1], M.LIGA)


class Conferir(unittest.TestCase):
    def test_mudou(self):
        a = bytes(C.W * C.H * 3); b = bytearray(a); b[0:30] = b"\xff" * 30
        self.assertEqual(C.mudou(a, a), 0); self.assertEqual(C.mudou(a, bytes(b)), 10)

    def test_rascunho_desliga_todo_texto(self):
        self.assertIn("|| true {", M.PALCO.format(ns="x", mudo="true")); self.assertIn("|| false {", M.PALCO.format(ns="x", mudo="false"))

    @unittest.skipUnless(motor_pronto(), "sem o Bloodshot instalado")
    def test_tres_defeitos_plantados(self):
        """Linha apagada da cena, objeto coberto por outro e objeto que sai da tela: os três têm que ser pegos."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t) / "m"
            shutil.copytree(EX, t, ignore=shutil.ignore_patterns("cenas", "saida"))
            d = json.loads((t / "batidas.json").read_text(encoding="utf-8")); d["nome"] = "teste-defeitos"
            c = {x["id"]: x for x in d["cenas"]}
            pega = lambda i, n: next(o for o in c[i]["objetos"] if o["nome"] == n)
            nuvem = pega("c04", "nuvem"); nuvem.update(x=100, y=420, w=120, anda={"x": 0})
            c["c04"]["objetos"].remove(nuvem); c["c04"]["objetos"].insert(0, nuvem)
            pega("c05", "menina").update(x=955, anda={"x": 300, "de": 0, "ate": 0.2})
            (t / "batidas.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
            M.montar(t / "batidas.json")
            cena = t / "cenas/cena_c01.blood"
            cena.write_text("\n".join(l for l in cena.read_text(encoding="utf-8").split("\n") if '"c01/prisma"' not in l), encoding="utf-8")
            r = subprocess.run([sys.executable, FERR / "montar.py", t / "batidas.json"], capture_output=True, text=True)
            self.assertIn("Mantidas como você editou: c01", r.stdout)
            r = subprocess.run([sys.executable, FERR / "conferir.py", t / "batidas.json", "--saida", t / "r.json"], capture_output=True, text=True)
            sumiu = {(i["cena"], i["objeto"]) for i in json.loads((t / "r.json").read_text(encoding="utf-8"))["itens"]
                     if i["situacao"].startswith("SUMIU")}
        self.assertEqual(sumiu, {("c01", "prisma"), ("c04", "nuvem"), ("c05", "menina")}, r.stdout)
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
