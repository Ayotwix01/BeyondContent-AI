def caption_timing(script, words_per_second=2.5):
    words = script.split(); captions=[]
    for index in range(0, len(words), 8):
        chunk = words[index:index + 8]
        captions.append({"start": index / words_per_second, "end": (index + len(chunk)) / words_per_second, "text": " ".join(chunk)})
    return captions
