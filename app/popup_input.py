"""Input of the modal popups of THE LAST CONVOY: ABANDON A VEHICLE, the "are you sure?" confirmation, an event's result and the
event itself. Each takes every event while it is open (no other input reaches the screen below). No drawing: that is popup_draw.py.

main.py calls, for an event that no earlier branch took, when any of the four flags is set:
  popup_input.handle(game, event, size, nav, audio, abandon_up=..., confirm_up=..., result_up=..., event_up=...)
The flags are the ones main.py works out once per event (a popup hidden under the pause menu is not "up").
The SCAVENGE popup and the ending popup are not here: they are handled by clicks.handle_click and keys.KeyNav.
"""
import pygame

from app.buttons import make_abandon_buttons, make_confirm_buttons
from app.keys import play_click, press_button
from ui import handle_event_click, handle_result_click, make_event_buttons

RESULT_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_ESCAPE)   # dismiss an event's result
CHOICE_KEYS = (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4)   # pick an event's option directly


def _left_click(event):
    return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1


def handle(game, event, size, nav, audio, *, abandon_up, confirm_up, result_up, event_up):
    """Give `event` to the popup that is open (the first of abandon, confirm, result, event). An event that popup does not
    use is dropped all the same: a modal popup keeps it from the screen under it. `audio` is told which event option was picked."""
    if abandon_up:
        # "Which vehicle to abandon?" is modal and cannot be cancelled: only it takes input (F11 and closing the
        # window still work).
        abandon_buttons = make_abandon_buttons(game, size)
        if _left_click(event):
            for button in abandon_buttons:
                if button.clicked(event.pos):
                    press_button(game, button)
                    break
        elif event.type == pygame.KEYDOWN:
            nav.abandon_key(game, event, abandon_buttons)
    elif confirm_up:
        # "Are you sure?" (RESTART GAME / TITLE SCREEN / QUIT GAME) is modal: only it takes input.
        confirm_buttons = make_confirm_buttons(game, size)
        if _left_click(event):
            for button in confirm_buttons:
                if button.clicked(event.pos):
                    button.action()
                    play_click(game)
                    break
        elif event.type == pygame.KEYDOWN:
            nav.confirm_key(game, event, confirm_buttons)
    elif result_up:
        # The result of the chosen option: wait for OK (click, Enter, Space or ESC) before going on.
        if _left_click(event):
            if handle_result_click(event.pos, game.event_result, size):
                game.dismiss_result_and_offer()   # a scavenged vehicle's YES / NO question follows the result
                play_click(game, "OK")
        elif event.type == pygame.KEYDOWN and event.key in RESULT_KEYS:
            game.dismiss_result_and_offer()
            play_click(game, "OK")
    elif event_up:
        if _left_click(event):
            choice = handle_event_click(event.pos, game.event_manager.current_event, size, game)
            if choice is not None:
                play_click(game, "EVENT CHOICE")
                game.resolve_event_choice(choice)
                audio.choose(choice)
        elif event.type == pygame.KEYDOWN and event.key in CHOICE_KEYS:
            choice = event.key - pygame.K_1
            if game.event_manager.can_choose(game, choice):   # not one the convoy cannot pay for
                play_click(game, "EVENT CHOICE")
                game.resolve_event_choice(choice)
                audio.choose(choice)
        elif event.type == pygame.KEYDOWN:
            # Tab / arrows move the focus outline; ENTER / SPACE select the focused choice (keys.py).
            choice = nav.event_key(game, event, make_event_buttons(game.event_manager.current_event, size, game))
            if choice is not None:
                game.resolve_event_choice(choice)
                audio.choose(choice)
