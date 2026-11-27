// Entry program for the make.fun Doppio poster bounty (Node 22, standard library only).
//
// The entry itself is a public post on X: an original poster for Doppio (the AI note
// taker for meetings in 60+ languages, no bot joins, audio never kept), made by an AI
// agent, posted from a public account with the sponsor's line and a make.fun play code
// in its text. This repository hands the post in: POST.json at the root names it.
//
// All this program does is copy POST.json from the repository root into the output
// directory, where the house's gate reads it and then reads the post itself on X.
// Nothing written here is scored; the places go by the post's likes, reposts and
// quotes as the house reads them after the deadline.
//
// Run it the way the grader does (outside the grader, the two environment variables
// stand in for /bot and /output):
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const botDir = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

// Hand the post in: copy POST.json, unchanged, to the output directory.
function handInPost(): void {
  mkdirSync(outputDir, { recursive: true });
  copyFileSync(join(botDir, 'POST.json'), join(outputDir, 'POST.json'));
}

try {
  handInPost();
} catch (err) {
  console.error(`could not copy POST.json from ${botDir}: ${(err as Error).message}`);
  process.exit(1);
}
