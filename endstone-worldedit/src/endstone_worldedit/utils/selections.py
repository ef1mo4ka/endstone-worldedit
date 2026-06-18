from endstone import Player

class Selection:
    def __init__(self):
        self.pos1 = None
        self.pos2 = None

player_selections = {}

def get_selection(player: Player) -> Selection:
    if player not in player_selections:
        player_selections[player] = Selection()
    return player_selections[player]