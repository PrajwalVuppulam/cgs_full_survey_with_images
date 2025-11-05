

# --- Helper: show image + prompt + choices until response ---
def show_image_and_choices(win, img_path, prompt_text, choices, required=False, pos=(0,-220), cols=3):
    """
    Draw the image, prompt and choice buttons every frame until a response is made.
    Returns (answer, rt_seconds).
    """
    from psychopy import visual, event, core
    img_stim = None
    if img_path:
        try:
            img_stim = visual.ImageStim(win, image=img_path, pos=(0,150), size=(350,210), interpolate=True)
        except Exception as e:
            print(f'Warning: failed to create ImageStim for {img_path}:', e)
            img_stim = None

    prompt_stim = visual.TextStim(win, text=prompt_text + (' *' if required else ''), pos=(0,-40), height=26, wrapWidth=1000, color='black')

    # Prepare choice buttons (simple Rect + Text layout)
    n = max(1, len(choices))
    cols = min(cols, n)
    rows = (n + cols - 1) // cols
    btns = []
    btn_w, btn_h = 300, 70
    start_x = - (cols * (btn_w + 40) - 40) / 2 + btn_w/2
    start_y = pos[1] + (rows-1)*(btn_h + 20)/2
    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx >= n: break
            x = start_x + c*(btn_w + 40)
            y = start_y - r*(btn_h + 20)
            rect = visual.Rect(win, width=btn_w, height=btn_h, pos=(x,y), lineColor='black', fillColor=None)
            txt = visual.TextStim(win, text=choices[idx], pos=(x,y), height=20, color='black')
            btns.append((rect, txt, choices[idx]))
            idx += 1

    mouse = event.Mouse(visible=True, win=win)
    clock = core.Clock(); clock.reset()

    while True:
        # draw everything
        if img_stim:
            img_stim.draw()
        prompt_stim.draw()
        for rect, txt, _ in btns:
            rect.draw(); txt.draw()
        win.flip()

        # check keys
        keys = event.getKeys(keyList=['f','j','escape','1','2','3','4'], timeStamped=clock)
        if keys:
            key, ktime = keys[0]
            if key == 'escape':
                core.quit()
            # map numeric keys to choices if present
            if key in ['1','2','3','4']:
                idx = int(key)-1
                if 0 <= idx < len(choices):
                    return choices[idx], round(ktime, 4)
            # also map f/j to first/last
            if key == 'f' and len(choices) >= 1:
                return choices[0], round(ktime, 4)
            if key == 'j' and len(choices) >= 2:
                return choices[1], round(ktime, 4)

        # check mouse clicks
        if mouse.getPressed()[0]:
            mx, my = mouse.getPos()
            core.wait(0.05)
            for rect, txt, label in btns:
                rx, ry = rect.pos
                rw, rh = rect.width, rect.height
                if (rx - rw/2) <= mx <= (rx + rw/2) and (ry - rh/2) <= my <= (ry + rh/2):
                    return label, round(clock.getTime(), 4)
        core.wait(0.01)

# --- end helper ---

"""
cgs_full_survey_noimages.py

PsychoPy experiment reproducing the Google Form from the uploaded PDF.
- Page 1: Demographics (Email, Name, Gender, Age, Current Location, Education, Familiarity 1-5)
- Page 2: Visual judgments (Q8-Q25). Image placeholders are used where images are required.
- Records per-question RT (seconds) and total_rt_s, saves to data/responses_master.csv
- Run locally with PsychoPy (standalone app) or python if psychopy installed.

Note: Replace placeholder text with actual images if/when available. If you have images
named q8A.png and q8B.png etc. you can modify the code where indicated to show them.
"""

from psychopy import visual, core, event
import csv, os, time

# Output setup
outdir = 'data'
os.makedirs(outdir, exist_ok=True)
master_fname = os.path.join(outdir, 'responses_master.csv')

# Define the survey structure based on the PDF
PAGES = [
    # Page 1 - Demographics
    [
        {'type': 'text', 'name': 'email', 'prompt': 'Email', 'required': True},
        {'type': 'text', 'name': 'name', 'prompt': 'Name', 'required': True},
        {'type': 'text', 'name': 'gender', 'prompt': 'Gender', 'required': True},
        {'type': 'text', 'name': 'age', 'prompt': 'Age', 'required': True},
        {'type': 'text', 'name': 'current_location', 'prompt': 'Current Location', 'required': True},
        {'type': 'text', 'name': 'education', 'prompt': 'Education', 'required': True},
        {'type': 'choice', 'name': 'familiarity', 'prompt': 'Familiarity with Cognitive Science (1 = Not at all; 5 = Very familiar)', 'choices': ['1','2','3','4','5'], 'required': True}
    ],
    # Page 2 - Visual illusion trials (placeholders)
    # Q8-Q21: "Which of the two elements A and B appears longer?" choices: A>B, A=B, A<B
    [
        {'type': 'choice', 'name': 'q8', 'prompt': 'Q8: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q8)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q9', 'prompt': 'Q9: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q9)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q10', 'prompt': 'Q10: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q10)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q11', 'prompt': 'Q11: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q11)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q12', 'prompt': 'Q12: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q12)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q13', 'prompt': 'Q13: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q13)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q14', 'prompt': 'Q14: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q14)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q15', 'prompt': 'Q15: Select the longer line (ignore the arrow heads) (Placeholder - replace with image for Q15)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q16', 'prompt': 'Q16: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q16)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q17', 'prompt': 'Q17: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q17)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q18', 'prompt': 'Q18: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q18)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q19', 'prompt': 'Q19: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q19)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q20', 'prompt': 'Q20: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q20)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        {'type': 'choice', 'name': 'q21', 'prompt': 'Q21: Which of the two elements A and B appears longer? (Placeholder - replace with image for Q21)', 'choices': ['A>B','A=B','A<B'], 'required': True},
        # Q22-Q25: other multiple-choice items per PDF
        {'type': 'choice', 'name': 'q22', 'prompt': 'Q22: The two lines are', 'choices': ['Bent outwards','Bent inwards','They are parallel to each other'], 'required': True},
        {'type': 'choice', 'name': 'q23', 'prompt': 'Q23: The black line is continued by?', 'choices': ['Blue line','Red line','None of the above'], 'required': True},
        {'type': 'choice', 'name': 'q24', 'prompt': 'Q24: The circles appear to be', 'choices': ['Concentric','Spiral','None of the above'], 'required': True},
        {'type': 'choice', 'name': 'q25', 'prompt': 'Q25: The lines are', 'choices': ['Sloped','Parallel','None of the above'], 'required': True}
    ]
]

# Build header
def build_header(pages):
    header = ['timestamp']
    for page in pages:
        for q in page:
            header.append(q['name'])
            header.append(q['name'] + '_rt_s')
    header.append('total_rt_s')
    if not os.path.isfile(master_fname):
        with open(master_fname, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(header)
    return header

# UI helpers
def get_typed_text(win, prompt, required=False, pos=(0,0), max_chars=400):
    prompt_stim = visual.TextStim(win, text=prompt + (' *' if required else ''), pos=(pos[0], pos[1]+80), color='black', height=24, alignHoriz='left')
    instr_stim = visual.TextStim(win, text='Type your answer and press ENTER to continue.', pos=(pos[0], pos[1]+40), color='gray', height=16, alignHoriz='left')
    typed = ''
    display = visual.TextStim(win, text=typed + '_', pos=pos, color='black', height=20, alignHoriz='left')
    clock = core.Clock(); clock.reset()
    while True:
        prompt_stim.draw(); instr_stim.draw()
        display.text = typed + ('_' if int((clock.getTime()*2) % 2) == 0 else '')
        display.draw()
        win.flip()
        keys = event.waitKeys()
        for k in keys:
            if k in ['return','enter']:
                if required and typed.strip() == '':
                    warn = visual.TextStim(win, text='This question is required. Please type an answer.', pos=(0,pos[1]-80), color='red', height=18)
                    warn.draw(); win.flip(); core.wait(1.0)
                    break
                return typed.strip(), clock.getTime()
            elif k == 'backspace':
                typed = typed[:-1]
            elif k == 'escape':
                core.quit()
            else:
                if len(k) == 1 and len(typed) < max_chars:
                    typed += k
        core.wait(0.01)

def get_choice_click(win, prompt, choices, required=False, pos=(0,0), cols=None, btn_size=(220,60)):
    n = len(choices)
    if cols is None: cols = min(n, 3)
    spacing_x = btn_size[0] + 20; spacing_y = btn_size[1] + 20
    rects = []; labels = []; grid = []
    for i in range(n):
        r = i // cols; c = i % cols; grid.append((r,c))
    max_row = max(r for r,c in grid)+1; max_col = min(cols, n)
    start_x = -((max_col-1) * spacing_x)/2; start_y = ((max_row-1) * spacing_y)/2
    for i, ch in enumerate(choices):
        r, c = grid[i]; x = start_x + c*spacing_x; y = start_y - r*spacing_y
        rect = visual.Rect(win, width=btn_size[0], height=btn_size[1], pos=(x, y+pos[1]), lineColor='black', fillColor=None)
        label = visual.TextStim(win, text=ch, pos=(x, y+pos[1]), height=18, color='black', wrapWidth=btn_size[0]-10)
        rects.append(rect); labels.append(label)
    prompt_stim = visual.TextStim(win, text=prompt + (' *' if required else ''), pos=(0,pos[1]+120), color='black', height=22, alignHoriz='center', wrapWidth=900)
    mouse = event.Mouse(visible=True, win=win)
    clock = core.Clock(); clock.reset()
    while True:
        prompt_stim.draw()
        for i, r in enumerate(rects):
            r.fillColor = None; r.draw(); labels[i].draw()
        win.flip()
        if mouse.getPressed()[0]:
            mx, my = mouse.getPos()
            while mouse.getPressed()[0]: core.wait(0.01)
            for i, r in enumerate(rects):
                rx, ry = r.pos; w, h = r.width, r.height
                if (rx - w/2) <= mx <= (rx + w/2) and (ry - h/2) <= my <= (ry + h/2):
                    return choices[i], clock.getTime()
        if 'escape' in event.getKeys(): core.quit()
        core.wait(0.01)

# Main runner
def run_survey(pages):
    win = visual.Window([1200,800], color='white', units='pix', fullscr=False)
    title = visual.TextStim(win, text='CGS401 Group B - Survey', pos=(0,340), height=28, color='black')
    instr = visual.TextStim(win, text='Press SPACE to begin. For text questions: type and press ENTER. For choice questions: click your answer.', pos=(0,300), height=16, color='black')
    title.draw(); instr.draw(); win.flip()
    event.waitKeys(keyList=['space','return','enter'])
    header = build_header(pages)
    row = {}
    start_total = core.getTime()
    # iterate pages
    for p_idx, page in enumerate(pages, start=1):
        page_title = visual.TextStim(win, text=f'Page {p_idx} / {len(pages)}', pos=(0,360), height=20, color='black')
        page_title.draw(); win.flip(); core.wait(0.2)
        for q in page:
            qtype = q.get('type'); name = q.get('name'); prompt = q.get('prompt'); required = q.get('required', False)
            # Visual placeholder note for image-based items
            if 'Placeholder' in prompt or 'replace with image' in prompt.lower():
                # show placeholder panel so researcher can swap to images later
                note = visual.TextStim(win, text='[IMAGE PLACEHOLDER]\nWhen you have the images, replace the placeholder text with an ImageStim in the code (instructions in comments).', pos=(0,140), color='gray', height=16, alignHoriz='center', wrapWidth=1000)
                note.draw()
            
            if qtype == 'text':
                ans, rt = get_typed_text(win, prompt, required=required, pos=(-380,40))
            else:
                # Attempt to show a single image for image-based questions (q8..q25).
                # Looks for files named exactly like the question (q8.png, q8.jpg, q8.jpeg, q8.bmp).
                
                # Robust image search: check images/<name>.* first, then ./<name>.*
                img_path = None
                search_paths = [
                    os.path.join(os.getcwd(), 'images', f"{name}"),  # images/filename (no ext)
                    os.path.join(os.getcwd(), f"{name}")  # cwd/filename (no ext)
                ]
                for base in search_paths:
                    for ext in ('.png', '.jpg', '.jpeg', '.bmp'):
                        candidate = base + ext
                        if os.path.exists(candidate):
                            img_path = candidate
                            break
                    if img_path:
                        break
                if not img_path:
                    print(f'Warning: no image found for {name}. Looked in: ' + ', '.join([p + e for p in search_paths for e in ('.png','.jpg','.jpeg','.bmp')]))
                else:
                    try:
                        img_stim = visual.ImageStim(win, image=img_path, pos=(0,150), size=(350,210), interpolate=True)
                        img_stim.draw()
                        # draw the prompt below the image so both are visible on one page
                        prompt_stim = visual.TextStim(win, text=prompt + (' *' if required else ''), pos=(0,-40), height=26, color='black', wrapWidth=1000)
                        prompt_stim.draw()
                        win.flip()
                        core.wait(0.05)
                    except Exception as e:
                        print(f'Warning: failed to load image for {name} at {img_path}:', e)

                    except Exception as e:
                        # if image fails, continue silently to choice screen
                        print(f'Warning: failed to load image for {name} at {img_path}:', e)
                # collect the choice as previously
                ans, rt = show_image_and_choices(win, img_path, prompt, q.get('choices', []), required=required, pos=(0,-220), cols=min(len(q.get('choices', [])), 4))
            row[name] = ans
            row[name + '_rt_s'] = round(rt, 4)
            core.wait(0.12)

    total_rt = core.getTime() - start_total
    row['total_rt_s'] = round(total_rt, 4)
    row['timestamp'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())
    # append to csv in header order
    with open(master_fname, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        out = [row.get(col, '') for col in header]
        writer.writerow(out)
    thanks = visual.TextStim(win, text='Thank you! Your response has been saved.', height=22, color='black')
    thanks.draw(); win.flip(); core.wait(1.5)
    win.close(); core.quit()

if __name__ == '__main__':
    run_survey(PAGES)
