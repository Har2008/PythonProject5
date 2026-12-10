from save_system import (
    initialize_database,
    save_coins,
    load_coins
)

initialize_database()

print("Previously saved:", load_coins())

save_coins(500)

print("Now saved:", load_coins())