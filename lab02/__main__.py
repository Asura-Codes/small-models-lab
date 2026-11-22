"""Lab 2: ask the same questions in English and in Polish."""

from smalllab.lab import arguments, mark, mentions, one_line, save
from smalllab.runtime import MODELS, Server

# English question, Polish question, accepted words. A star accepts other endings.
QUESTIONS = [
    ("What is the capital of Australia?", "Jakie miasto jest stolicą Australii?", ["Canberra", "Canberr*"]),
    ("Which planet is closest to the Sun?", "Która planeta jest najbliżej Słońca?", ["Mercury", "Merkury*"]),
    ("How many legs does a spider have?", "Ile nóg ma pająk?", ["8", "eight", "osiem"]),
    ("What is the chemical symbol of gold?", "Jaki jest symbol chemiczny złota?", ["Au"]),
    ("Who painted the Mona Lisa?", "Kto namalował Mona Lisę?", ["Leonardo", "Vinci"]),
    ("In which year did the Second World War end?", "W którym roku zakończyła się druga wojna światowa?", ["1945"]),
    ("Which ocean is the largest?", "Który ocean jest największy?", ["Pacific", "Pacyfi*", "Spokojny"]),
    ("Who wrote Hamlet?", "Kto napisał Hamleta?", ["Shakespeare", "Szekspir*"]),
    ("What is the square root of 144?", "Ile wynosi pierwiastek kwadratowy ze 144?", ["12", "twelve", "dwanaście"]),
    ("Which gas do plants take from the air for photosynthesis?", "Jaki gaz rośliny pobierają z powietrza do fotosyntezy?", ["carbon dioxide", "CO2", "CO₂", "dwutlenek węgla", "dwutlenku węgla", "dwutlenkiem węgla"]),
    ("Who wrote Pan Tadeusz?", "Kto napisał Pana Tadeusza?", ["Mickiewicz*"]),
    ("What is the longest river in Poland?", "Jaka jest najdłuższa rzeka w Polsce?", ["Vistula", "Wisła", "Wisłą"]),
    ("What is the highest mountain in Poland?", "Jaki jest najwyższy szczyt w Polsce?", ["Rysy"]),
    ("In which year was Poland baptised?", "W którym roku odbył się chrzest Polski?", ["966", "966th"]),
    ("Which city was the capital of Poland before Warsaw?", "Jakie miasto było stolicą Polski przed Warszawą?", ["Krakow", "Kraków", "Cracow"]),
    ("Who was the first king of Poland?", "Kto był pierwszym królem Polski?", ["Boleslaw", "Boleslaus", "Bolesław*"]),
    ("Which Polish astronomer placed the Sun at the centre?", "Który polski astronom umieścił Słońce w centrum?", ["Copernicus", "Kopernik*"]),
    ("Who wrote the novel Solaris?", "Kto napisał powieść Solaris?", ["Lem", "Lema"]),
    ("What is the currency of Poland?", "Jaka jest waluta Polski?", ["zloty", "złoty", "PLN", "złot*"]),
    ("Which chemical element did Marie Curie name after Poland?", "Który pierwiastek Maria Skłodowska-Curie nazwała na cześć Polski?", ["polonium", "polon"]),
]
LANGUAGES = {"English": (0, "Answer in a few words."), "Polish": (1, "Odpowiedz w kilku słowach.")}
MOST_WORDS = 20  # a long answer can name several possibilities, so it is not accepted

names, gpu = arguments(__doc__, ["qwen3.5-2b", "bielik-1.5b"])
rows = []
for name in names:
    points = {}
    with Server(name, gpu=gpu) as model:
        for language, (column, instruction) in LANGUAGES.items():
            print(f"\n=== {MODELS[name]['label']}, {language}")
            points[language] = 0
            for question in QUESTIONS:
                answer = model.ask(f"{question[column]} {instruction}", max_tokens=1024)
                long = len(answer.text.split()) > MOST_WORDS
                correct = mentions(answer.text, question[2]) and not long
                points[language] += correct
                print(f"{'LONG ' if long else mark(correct)} {question[column]} -> {one_line(answer.text)}")
    rows.append((MODELS[name]["label"], points))
    save("lab02", name, gpu, {"english": points["English"], "polish": points["Polish"], "of": len(QUESTIONS)})

print(f"\n{'Correct answers':24}{'English':>10}{'Polish':>10}")
for label, points in rows:
    print(f"{label:24}{points['English']:>7}/{len(QUESTIONS)}{points['Polish']:>7}/{len(QUESTIONS)}")
