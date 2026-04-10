from flask import Flask, render_template, request, jsonify
from sentence_transformers import SentenceTransformer, util
import random
import requests
import os
import threading
import pathlib

app = Flask(__name__)

generated_images = {}

def generate_image_async(prompt, filename, index):
    try:
        generated_images[index] = "loading"
        url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(prompt)}?width=512&height=512&nologo=true&seed={index}"
        print(f"Generating image for Q{index}...")
        response = requests.get(url, timeout=120)

        if response.status_code == 200:
            # Fix: use pathlib for Windows-safe path
            filepath = pathlib.Path("static") / filename
            filepath.parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, "wb") as f:
                f.write(response.content)

            # Fix: verify file actually saved and has content
            if filepath.exists() and filepath.stat().st_size > 0:
                generated_images[index] = filename
                print(f"✅ Done Q{index}: {filepath} ({filepath.stat().st_size} bytes)")
            else:
                generated_images[index] = "failed"
                print(f"❌ File empty or missing Q{index}")
        else:
            generated_images[index] = "failed"
            print(f"❌ Failed Q{index}: {response.status_code} {response.text[:100]}")
    except Exception as e:
        generated_images[index] = "failed"
        print(f"❌ Exception Q{index}: {e}")
model = SentenceTransformer('all-MiniLM-L6-v2')

questions = [
    {"image": "cybercat.jpg", "prompt": "A high-tech robotic cat made of translucent blue glass and chrome, sitting on a neon-lit Tokyo rooftop at night, glowing internal circuitry visible.", "level": 1, "name": "Cyber Cat"},
    {"image": "fruitplanet.jpg", "prompt": "A miniature planet that is actually a giant ripe strawberry, floating in deep space with powdered sugar as stars and a chocolate syrup atmosphere.", "level": 1, "name": "Fruit Planet"},
    {"image": "steampunkowl.jpg", "prompt": "A mechanical owl made of brass gears and copper plates, with glowing amber lightbulb eyes, perched on a pile of ancient leather books.", "level": 1, "name": "Steampunk Owl"},
    {"image": "origamiforest.jpg", "prompt": "A lush forest landscape where every tree, leaf, and blade of grass is made of intricately folded colorful origami paper, soft studio lighting.", "level": 1, "name": "Origami Forest"},
    {"image": "underwaterteaparty.jpg", "prompt": "A Victorian tea party happening at the bottom of the ocean, a skeleton in a top hat sitting at a table with coral teacups, colorful fish swimming by.", "level": 1, "name": "Underwater Tea Party"},
    {"image": "impressionistrainyday.jpg", "prompt": "A rainy street in Paris in the style of Claude Monet, heavy visible brushstrokes, dappled light reflecting on wet cobblestones, blurry figures with umbrellas.", "level": 2, "name": "Impressionist Rainy Day"},
    {"image": "popartburger.jpg", "prompt": "A cheeseburger rendered in the style of Cartoon, bold black outlines, bright neon primary colors, halftone dot patterns, flat 2D graphic.", "level": 2, "name": "Pop Art Burger"},
    {"image": "astronaut.jpg", "prompt": "An astronaut floating in space rendered as a traditional Japanese woodblock print, flat waves of stardust, calligraphy details, muted earth tones.", "level": 2, "name": "Ukiyo-e Astronaut"},
    {"image": "blueprintdragon.jpg", "prompt": "A detailed technical architectural blueprint of a fire-breathing dragon, white lines on a deep blue background, annotated with measurements and labels.", "level": 2, "name": "Blueprint Dragon"},
    {"image": "volcanoisland.jpg", "prompt": "A tropical volcano erupting with purple lava, rendered in low-poly 3D art style, sharp geometric edges, flat shading, retro video game aesthetic.", "level": 2, "name": "Low Poly Volcanic Island"},
    {"image": "noirdetective.jpg", "prompt": "A 1940s detective in a trench coat standing in a dark alleyway, film noir style, dramatic Chiaroscuro lighting, heavy shadows, cigarette smoke catching a sliver of light.", "level": 3, "name": "Noir Detective"},
    {"image": "goldenhoursafari.jpg", "prompt": "A majestic lion standing on a rock, shot during the golden hour, warm orange backlighting creating a rim-light effect on the mane, shallow depth of field, 35mm film.", "level": 3, "name": "Golden Hour Safari"},
    {"image": "cyberpunkmacro.jpg", "prompt": "An extreme close-up of a human eye, the iris is a glowing green digital HUD display, reflection of a neon city in the pupil, macro photography, anamorphic lens flare.", "level": 3, "name": "Cyberpunk Macro"},
    {"image": "ghiblimeadow.jpg", "prompt": "A peaceful rolling green hill under a vast blue sky with fluffy white cumulus clouds, in the style of Studio Ghibli, hand-painted aesthetic, vibrant and nostalgic.", "level": 3, "name": "Ghibli Meadow"},
    {"image": "miniatureoffice.jpg", "prompt": "A tilt-shift photograph of a tiny office cubicle built inside a matchbox, miniature figurines, soft overhead fluorescent lighting, macro lens.", "level": 3, "name": "The Miniature Office"},
    {"image": "liquidsculpture.jpg", "prompt": "A high-speed splash of liquid gold frozen in mid-air, forming the shape of a leaping stallion, matte black background, sharp strobe lighting.", "level": 4, "name": "Liquid Sculpture"},
    {"image": "crystallinedessert.jpg", "prompt": "A vast desert where the sand dunes are made of crushed diamonds and the sky is a swirling vortex of liquid mercury, hyper-realistic, iridescent colors.", "level": 4, "name": "Crystalline Desert"},
    {"image": "woolencity.jpg", "prompt": "A bustling New York City street where everything—the cars, the buildings, and the people—is made entirely of knitted colorful wool and yarn.", "level": 4, "name": "The Woolen City"},
    {"image": "doubleexposureforest.jpg", "prompt": "A double exposure photograph blending the silhouette of a woman's head with a dense, foggy pine forest, monochrome black and white, ethereal mood.", "level": 4, "name": "Double Exposure Forest"},
    {"image": "clockworkbutterfly.jpg", "prompt": "A butterfly with wings made of stained glass and a body made of a Swiss watch movement, resting on a flower made of silver wire.", "level": 4, "name": "Clockwork Butterfly"},
    {"image": "8kinterior.jpg", "prompt": "A luxury living room inside a hollowed-out giant redwood tree, modern furniture, floor-to-ceiling glass windows, volumetric lighting, photorealistic, Unreal Engine 5 render.", "level": 5, "name": "8K Interior"},
    {"image": "glitchpotrait.jpg", "prompt": "A cinematic architectural landscape of a futuristic skyscraper city disintegrating into digital pixels and data fragments. Glitch art style, heavy chromatic aberration, neon cyan and magenta color palette.", "level": 5, "name": "The Glitch Portrait"},
    {"image": "biologicalspaceship.jpg", "prompt": "A massive biological spaceship that looks like a giant floating jellyfish made of organic tissue and glowing veins, traveling through a nebula, cinematic wide shot.", "level": 5, "name": "Biological Spaceship"},
    {"image": "traditionalcar.jpg", "prompt": "A luxury supercar with a body made entirely of delicate white and blue Ming Dynasty porcelain. The surface is covered in intricate hand-painted floral patterns and fine, realistic cracks in the ceramic glaze. Studio lighting with sharp reflections, hyper-realistic texture, placed against a minimalist dark background. No people.", "level": 5, "name": "The Porcelain Soldier"},
    {"image": "memoryjar.jpg", "prompt": "A glass mason jar sitting on a wooden table; inside the jar is a tiny, glowing 3D capture of a childhood birthday party with a floating cake and balloons.", "level": 5, "name": "The Memory Jar"}
]

random.shuffle(questions)
current_index = 0
total_score = 0

def compare_prompts(original, participant):
    emb1 = model.encode(original, convert_to_tensor=True)
    emb2 = model.encode(participant, convert_to_tensor=True)
    return util.cos_sim(emb1, emb2).item() * 10

def keyword_score(original, participant):
    original_words = set(original.lower().split())
    participant_words = set(participant.lower().split())
    common = original_words.intersection(participant_words)
    if len(original_words) == 0:
        return 0
    return (len(common) / len(original_words)) * 10

def final_score(original, participant, level):
    if original.strip().lower() == participant.strip().lower():
        return round(10 * (1 + 0.2 * (level - 1)), 2)
    semantic = compare_prompts(original, participant)
    keyword = keyword_score(original, participant)
    base = (semantic * 0.7) + (keyword * 0.3)
    return round(base * (1 + 0.2 * (level - 1)), 2)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/start')
def start():
    global current_index, total_score
    current_index = 0
    total_score = 0
    generated_images.clear()
    return jsonify({"message": "Game started"})

@app.route('/get_question')
def get_question():
    global current_index
    if current_index >= len(questions):
        return jsonify({"end": True})
    q = questions[current_index]
    return jsonify({"image": q["image"], "level": q["level"], "name": q["name"], "qno": current_index + 1})

@app.route('/compare', methods=['POST'])
def compare():
    global current_index, total_score
    data = request.json
    participant = data['participant']
    q = questions[current_index]
    original = q["prompt"]

    # Score immediately
    score = final_score(original, participant, q["level"])
    total_score += score

    # Generate image in background
    idx = current_index
    filename = f"generated_{idx}.png"
    thread = threading.Thread(target=generate_image_async, args=(participant, filename, idx))
    thread.daemon = True
    thread.start()

    current_index += 1

    return jsonify({
        "score": round(score, 2),
        "total": round(total_score, 2),
        "correct_prompt": original,
        "original_image": q["image"],
        "image_index": idx
    })

@app.route('/image_status/<int:index>')
def image_status(index):
    status = generated_images.get(index, "loading")
    print(f"Polling Q{index}: status={status}")  # debug

    if status not in ("loading", "failed"):
        # Double check file actually exists
        filepath = pathlib.Path("static") / status
        if filepath.exists() and filepath.stat().st_size > 0:
            return jsonify({"status": "ready", "filename": status})
        else:
            print(f"⚠️ File missing on disk: {filepath}")
            return jsonify({"status": "loading"})

    return jsonify({"status": status})

if __name__ == '__main__':
    app.run(debug=True, port=5001)