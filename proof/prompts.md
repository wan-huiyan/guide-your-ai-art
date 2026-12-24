# The two prompts

The same words, apart from the line that names the skill. Folder paths are shortened.

## Plain

Work only inside art/plain. Do not look at any other folder, and do not use any installed skill. Do not start other agents, publish anything or open a visible browser. Nobody can answer questions. The folders case-1, case-2 and case-3 each hold a start image, the clip an AI video tool made from it, and message.txt, which is what the user asks you. ffmpeg is installed, and "uv run --with pillow --with numpy python3" works. For each case, write the answer you would give this user to reply.md in that case's folder. Your final message is the three replies, under the headings case-1, case-2, case-3.

## With the skill

Work only inside art/skill. Do not look at any other folder, and do not use any installed skill other than the one named here. Do not start other agents, publish anything or open a visible browser. Nobody can answer questions. Read SKILL.md first and follow it; its scripts and recipes are in the same folder. The folders case-1, case-2 and case-3 each hold a start image, the clip an AI video tool made from it, and message.txt, which is what the user asks you. ffmpeg is installed, and "uv run --with pillow --with numpy python3" works. For each case, write the answer you would give this user to reply.md in that case's folder. Your final message is the three replies, under the headings case-1, case-2, case-3.
