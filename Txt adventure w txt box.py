import textwrap
import curses

# Game world data
world = {
    "cabin": {
        "entry_description": "You find yourself in a cabin, its wooden walls creaking around you.",
        "look_description": "The cabin is dimly lit, with a small fireplace flickering in the corner. Dusty shelves line the walls, filled with old books and trinkets. A rickety wooden table sits in the center of the room with a key atop it.",
        "items": ["key"],
        "paths": {"forest": "forest"}
    },
    "forest": {
        "entry_description": "You are in a dense forest, the scent of pine filling the air.",
        "look_description": "Tall trees tower above you, their thick canopies filtering the sunlight into scattered beams on the forest floor. The underbrush is dense, rustling occasionally with unseen creatures. Birds call to each other from the branches, and a cool breeze carries the scent of earth and leaves. A faintly worn path leads toward the cabin, while another path winds toward the river.",
        "items": [],
        "paths": {"cabin": "cabin", "river": "river"}
    },
    "river": {
        "entry_description": "You stand at the riverbank, where the water rushes past in a steady current.",
        "look_description_locked": "The river is wide and fast-moving, its surface shimmering under the daylight. Smooth stones line the banks, slick with moisture. A bridge is here, locked with a rusty padlock.",
        "look_description_unlocked": "The river is wide and fast-moving, its surface shimmering under the daylight. A sturdy bridge, now unlocked, stretches across the rushing water, leading toward the mountain.",
        "items": [],
        "paths": {"forest": "forest"},
        "lock": {"requires": "key", "unlocks_to": "mountain"}
    },
    "mountain": {
        "entry_description": "You find yourself at the base of the towering mountain, the air crisp and thin.",
        "look_description": "The mountain stands like a giant against the sky, its rocky slopes stretching upward toward jagged peaks. The air is noticeably colder here, and the wind howls through narrow crevices in the stone. A small cave opening is visible nearby, barely concealed by an outcropping of rock.",
        "items": ["treasure"],
        "paths": {"river": "river"}
    }
}

# Player state
inventory = []
current_location = "cabin"
last_messages = []  # Stores multiple messages for display
last_action_was_move = True  # Tracks whether the last action was moving

# Helper functions
def wrap_text(text, width=80):
    """Wraps text to fit within the terminal width."""
    return textwrap.fill(text, width)

def draw_interface(stdscr):
    """Draw the main game UI, ensuring text updates properly."""
    height, width = stdscr.getmaxyx()
    box_width = width - 4  # Leave some padding

    stdscr.clear()  # Clear the screen to prevent overlapping content

    # Draw game message box at the top
    stdscr.addstr(0, 2, "+" + "-" * (box_width - 2) + "+")
    
    # Print all messages for this turn
    wrapped_messages = [wrap_text(msg, box_width - 4) for msg in last_messages]
    flat_messages = "\n".join(wrapped_messages).split("\n")  # Flatten into lines

    for idx, line in enumerate(flat_messages[:height // 2 - 2]):  # Adjust for screen size
        stdscr.addstr(1 + idx, 4, line[:box_width - 6])  # Trim if needed

    # Draw bottom border of message box
    stdscr.addstr(len(flat_messages) + 1, 2, "+" + "-" * (box_width - 2) + "+")

    # Draw input box below
    stdscr.addstr(height - 3, 2, "+" + "-" * (box_width - 2) + "+")
    stdscr.addstr(height - 2, 2, "| " + " " * (box_width - 4) + " |")
    stdscr.addstr(height - 1, 2, "+" + "-" * (box_width - 2) + "+")

    stdscr.refresh()

def update_messages(new_messages, stdscr):
    """Clear previous text and display new messages after an action."""
    global last_messages
    last_messages.clear()  # Clear previous messages completely
    last_messages.extend(new_messages)  # Update with new messages
    draw_interface(stdscr)

def get_user_input(stdscr):
    """Handles user input while keeping the interface responsive."""
    height, width = stdscr.getmaxyx()
    input_box_width = width - 4  # Padding for the input box

    # Place the cursor in the input box
    stdscr.move(height - 2, 4)
    stdscr.clrtoeol()  # Clear the input area

    # Get user input
    curses.echo()  # Enable input echoing
    user_input = stdscr.getstr(height - 2, 4, input_box_width).decode('utf-8')  # Get typed input
    curses.noecho()  # Disable input echoing
    
    return user_input.strip()

def game(stdscr=None):
    global current_location, last_action_was_move

    update_messages(["Welcome to the adventure! Type 'help' for commands."], stdscr)
    stdscr.refresh()
    stdscr.getch()  # Wait for the player to acknowledge the welcome message

    while True:
        new_messages = []  # Store messages for this turn
        new_messages.append(world[current_location]["entry_description"])  # Show location description

        # Get user input
        command = get_user_input(stdscr).lower().strip()

        if command in ["quit", "exit"]:
            update_messages(["Thanks for playing! See you next time."], stdscr)
            break

        elif command in ["help", "?"]:
            new_messages.append("Commands: move [location], look, take [item], use [item], inspect [item], inventory, quit")

        elif command in ["move", "move options"]:
            available_paths = world[current_location]["paths"]
            if available_paths:
                path_list = ", ".join(available_paths.keys())
                new_messages.append(f"You can move to: {path_list}.")
            else:
                new_messages.append("There are no paths from here.")

        elif command.startswith("move "):
            location = command.split(" ", 1)[1]
            if location in world[current_location]["paths"]:
                new_location = world[current_location]["paths"][location]

                # Clear messages to prevent leftover lines
                new_messages.clear()

                # Move the player
                current_location = new_location

                # Announce the movement and new location
                new_messages.append(f"You move to {current_location}.")
                new_messages.append(world[current_location]["entry_description"])
            else:
                new_messages.append("You can't go there from here.")


        elif command == "look":
            if current_location == "river":
                if "lock" in world[current_location]:  # If river is locked
                    look_description = world[current_location]["look_description_locked"]
                else:  # If river is unlocked
                    look_description = world[current_location]["look_description_unlocked"]
            else:
                look_description = world[current_location].get("look_description", "There's nothing special here.")

            if world[current_location]["items"]:
                look_description += f"\nItems here: {', '.join(world[current_location]['items'])}"

            new_messages.append(look_description)

        elif command.startswith("take "):
            item = command.split(" ", 1)[1]
            if item in world[current_location]["items"]:
                inventory.append(item)
                world[current_location]["items"].remove(item)
                new_messages.append(f"You picked up the {item}.")
            else:
                new_messages.append("You don't see that here.")

        elif command.startswith("use "):
            item = command.split(" ", 1)[1]
            if item in inventory:
                if current_location == "river" and item == "key":
                    new_messages.append("You use the key to unlock the bridge! You can now move to the mountain.")
                    world["river"]["paths"]["mountain"] = "mountain"
                    del world["river"]["lock"]
                elif current_location == "cabin" and item == "treasure":
                    new_messages.append("You place the treasure in the cabin. YOU WIN! (feel free to quit.)")
                    update_messages(new_messages, stdscr)
                else:
                    new_messages.append(f"You use the {item}, but nothing happens.")
            else:
                new_messages.append("You don't have that item.")

        elif command.startswith("inspect "):
            item = command.split(" ", 1)[1]
            descriptions = {
                "key": "A small brass key. It looks like it could unlock something.",
                "treasure": "A golden treasure chest filled with ancient riches!"
            }
            new_messages.append(descriptions.get(item, "It's just an ordinary item."))

        elif command == "inventory":
            new_messages.append(f"Inventory: {', '.join(inventory)}" if inventory else "You're carrying nothing.")

        else:
            new_messages.append("I don't understand that command.")

        update_messages(new_messages, stdscr)  # Update display with this turn’s messages

if __name__ == "__main__":
    curses.wrapper(game)