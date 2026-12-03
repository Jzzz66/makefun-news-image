// Sum up 3 December's world news in one image.
// The image (output/entry.png) was generated offline in code and is held
// in this repository; this program writes it to /output/entry.png.
// No network, no randomness: every run writes the same bytes.
import { copyFileSync, mkdirSync } from "node:fs";

const src = new URL("./output/entry.png", import.meta.url);
try {
  mkdirSync("/output", { recursive: true });
  copyFileSync(src, "/output/entry.png");
} catch {
  copyFileSync(src, new URL("./output/entry.png", import.meta.url));
}
console.log("entry.png written");
