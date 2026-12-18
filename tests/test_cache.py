"""Invalidación de la caché de fotogramas, con un Blender simulado (no requiere Blender)."""
import copy
import json
import os
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path
import blender_runner as br

FAKE = """#!{python}
import sys, json
from pathlib import Path
from PIL import Image
a = sys.argv[1:]
if a[:1] == ["--version"]:
    print("Blender 0.0.0 (simulado)"); sys.exit(0)
g = lambda k: a[a.index(k) + 1]
v = json.loads(Path(g("--project")).read_text())["video"]
out = Path(g("--output"))
for f in g("--frames").split(","):
    Image.new("RGB", (v["width"], v["height"]), (90, 120, 130)).save(out / f"frame_{{int(f):06d}}.png")
    (out / f"frame_{{int(f):06d}}.json").write_text(json.dumps({{"denoising": True}}))
"""


@unittest.skipIf(os.name == "nt", "El Blender simulado es un script ejecutable de POSIX")
class CacheTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.fake = self.root / "blender"
        self.fake.write_text(FAKE.format(python=sys.executable))
        self.fake.chmod(self.fake.stat().st_mode | stat.S_IEXEC)
        self.base = json.loads(Path("projects/v2_optics/project.json").read_text())

    def folder(self, change=None, quality="preview", device="CPU"):
        """Devuelve la carpeta de caché que usa el plano s001 para esa configuración."""
        data = copy.deepcopy(self.base)
        if change:
            change(data)
        project = self.root / "project.json"
        project.write_text(json.dumps(data))
        out = self.root / "out"
        before = set((out / data["id"] / quality / "s001").glob("*")) if (out / data["id"] / quality / "s001").exists() else set()
        br.render(project, out, quality, device, str(self.fake), still_only=True)
        after = set((out / data["id"] / quality / "s001").glob("*"))
        # Si no apareció carpeta nueva, se reutilizó una existente: se identifica por la firma actual.
        new = after - before
        if new:
            return next(iter(new)).name
        status = json.loads((out / data["id"] / quality / "status.json").read_text())
        return Path(status["shots"][0]["folder"]).name

    def test_identical_run_reuses_cache(self):
        self.assertEqual(self.folder(), self.folder())

    def test_caption_only_change_keeps_cache(self):
        a = self.folder()
        b = self.folder(lambda d: d["shots"][0].update(caption="Otro texto"))
        self.assertEqual(a, b)

    def test_visual_changes_invalidate_cache(self):
        base = self.folder()
        for name, change in (("camara", lambda d: d["shots"][0].update(camera="orbit")),
                             ("dof", lambda d: d["shots"][0].update(dof=True)),
                             ("fps", lambda d: d["video"].update(fps=24)),
                             ("semilla", lambda d: d["shots"][0].update(seed=99))):
            with self.subTest(name):
                self.assertNotEqual(base, self.folder(change))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Requiere FFmpeg")
    def test_v22_caption_edit_reuses_frames_and_updates_video(self):
        data = json.loads(Path("projects/v22_lighthouse/project.json").read_text())
        data["shots"] = data["shots"][:1]
        data["shots"][0]["duration"] = 2 / data["video"]["fps"]
        project = self.root / "v22.json"
        out = self.root / "out"
        dest = out / data["id"] / "preview"
        def run():
            project.write_text(json.dumps(data))
            br.render(project, out, "preview", "CPU", str(self.fake), burn_captions=True)
            return json.loads((dest / "status.json").read_text())
        first = run()
        clip = Path(first["shots"][0]["clip"])
        frames = sorted(clip.parent.glob("frame_*.png"))
        timestamps = [f.stat().st_mtime_ns for f in frames]
        self.assertEqual(len(frames), 2)
        old = (dest / "captioned.mp4").read_bytes()
        data["shots"][0]["caption"] = "Nuevo subtítulo"
        second = run()
        self.assertEqual(second["shots"][0]["state"], "cached")
        self.assertEqual(second["shots"][0]["clip"], str(clip))
        self.assertEqual([f.stat().st_mtime_ns for f in frames], timestamps)
        self.assertIn("Nuevo subtítulo", (dest / "captions.srt").read_text())
        self.assertNotEqual(old, (dest / "captioned.mp4").read_bytes())
        self.assertTrue(br.valid_video(dest / "captioned.mp4", data["video"], 2))

    def test_v3_visual_voice_energy_and_caption_timing(self):
        self.base=json.loads(Path("projects/v2_optics/project.json").read_text())
        self.base["schema"]=4
        self.base["shots"]=[dict(self.base["shots"][0],scene="mill_room",camera="sweep",action="explain")]
        duration=self.base["shots"][0]["duration"];fps=self.base["video"]["fps"]
        n=round(duration*fps)
        first=self.folder(lambda d:d["shots"][0].update(voice_energy=[0]*n))
        same=self.folder(lambda d:d["shots"][0].update(voice_energy=[0]*n,caption_end_frame=2))
        self.assertEqual(first,same)
        different=self.folder(lambda d:d["shots"][0].update(voice_energy=[1]*n))
        self.assertNotEqual(first,different)

    def test_partial_metadata_resume_only_missing_unit(self):
        folder=self.folder()
        directory=self.root/"out"/self.base["id"]/"preview"/"s001"/folder
        frames=sorted(directory.glob("frame_*.png"))
        self.assertGreaterEqual(len(frames),2)
        unchanged=frames[0].stat().st_mtime_ns
        broken=frames[1]
        broken.with_suffix(".json").write_text("{broken",encoding="utf-8")
        previous=broken.stat().st_mtime_ns
        self.assertEqual(folder,self.folder())
        self.assertEqual(frames[0].stat().st_mtime_ns,unchanged)
        self.assertNotEqual(broken.stat().st_mtime_ns,previous)
        self.assertTrue(br.record_valid(broken.with_suffix(".json")))

    def test_device_invalidates_cache(self):
        self.assertNotEqual(self.folder(), self.folder(device="GPU"))


if __name__ == "__main__":
    unittest.main()
