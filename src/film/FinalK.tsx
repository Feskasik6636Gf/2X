// Final assembly of the potato film: pre-edited picture (tools/assemble.sh -> public/shots/edit_k.mp4), word captions, mix.
import React from "react";
import { AbsoluteFill, OffthreadVideo, Audio, staticFile } from "remotion";
import { Captions, groupWords } from "./Captions";
import { WORDS_K } from "./words_k";
export const FINALK_FRAMES = 2194;
const CARDS = groupWords(WORDS_K);
export const FinalK: React.FC<{ audio?: boolean }> = ({ audio = false }) => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <OffthreadVideo src={staticFile("shots/edit_k.mp4")} muted />
    <Captions cards={CARDS} />
    {audio ? <Audio src={staticFile("audio/mix.wav")} /> : null}
  </AbsoluteFill>
);
