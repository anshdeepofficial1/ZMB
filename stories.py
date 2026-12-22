# Each beat specifies location, delivery speed, silence after speech and sound cue.
episodes = [
"""station|1.04|.55|bell|In my town, the last train stops for exactly one person.
street|1.02|.32|steps|Tonight, my name was on the board.
clock|.94|.65|tick|Which was strange. I'd never bought a ticket.
station|1.06|.28|rail|The train pulled in without a driver.
door|.99|.48|knock|Someone knocked on the inside of the door.
street|1.07|.25|steps|I took three steps back. So did the boy behind the glass.
door|.93|.7|bell|He had my face. Even the scar on my chin.
clock|1.02|.35|tick|Then he pointed up at the station clock.
station|1.08|.25|rail|The minute hand was moving backwards, faster and faster.
street|1.04|.45|steps|Across the street, every light in town went out.
door|.96|.6|knock|He held a little paper sign against the window.
door|.90|.85|bell|It said, don't let me off.""",
"""door|.97|.5|knock|The boy with my face begged me to keep the train doors shut.
clock|1.02|.3|tick|I had nine seconds to figure out why.
station|1.08|.35|rail|A voice on the platform started counting down.
door|1.02|.4|knock|The boy turned his sign around. There was a map.
street|1.06|.3|steps|Every house was crossed out in red, except mine.
station|.95|.5|bell|Then I heard my little sister calling from the platform.
street|1.08|.25|steps|She ran past me, straight toward the train.
door|1.05|.45|knock|I caught her sleeve just as the doors slid apart.
clock|.94|.65|tick|The countdown stopped at one.
station|1.02|.45|rail|She looked at the boy, then back at me.
street|.95|.65|steps|She reached into her pocket and pulled out two tickets.
door|.9|.8|bell|Both had my name. One was dated tomorrow.""",
"""door|1.02|.45|bell|Tomorrow's ticket had a message written in my own handwriting.
clock|.95|.55|tick|Turn the clock forward. Just one minute.
street|1.07|.28|steps|My sister gave me a boost onto the station wall.
clock|1.05|.36|tick|I reached through the broken glass and pushed the hand.
station|.97|.6|rail|For a second, nothing moved. Even the rain hung still.
door|1.02|.4|knock|Then the boy behind the window started getting older.
street|1.06|.32|steps|Lights came back on, one house at a time.
station|.97|.5|bell|I finally understood. He'd been riding for years.
clock|1.01|.4|tick|Every night he'd borrowed another minute to keep our town alive.
door|.96|.55|knock|I pressed my hand to the glass. He smiled.
station|1.03|.5|rail|The empty train rolled away as the sun came up.
street|.92|.8|bell|And for the first time in years, we had a morning."""]
def beats(part):
    if not 1 <= part <= len(episodes):
        raise ValueError("No authored continuation")
    for line in episodes[part-1].splitlines():
        scene,speed,pause,fx,words=line.split('|')
        yield scene,float(speed),float(pause),fx,words
