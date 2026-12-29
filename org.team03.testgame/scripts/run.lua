-- No rounds and no turns: whoever taps or rolls gets points until the time is up.

local function add(game, player, category, points)
  local mine = game.state[category]
  mine[player] = mine[player] + points
  scoreboard.update(player, category, mine[player])
end

return {
  onEvent = function(game, event)
    if event.type == "start" then
      game.state = { rolls = {}, taps = {} }
      local categories = { { id = "taps", label = "Taps" } }
      if game.granted("dice.roll") then
        dice.setup({ count = 2, sides = 6 })
        table.insert(categories, { id = "rolls", label = "Dice" })
      end
      scoreboard.setup(categories)
      for player = 1, #game.players do
        game.state.rolls[player] = 0
        game.state.taps[player] = 0
      end
      timer.start("end", 60000)

    elseif event.type == "roll" then
      local sum = 0
      for _, value in ipairs(dice.rollTable()) do sum = sum + value end
      add(game, event.player, "rolls", sum)

    elseif event.type == "action" and event.control == "tap" then
      add(game, event.player, "taps", 1)

    elseif event.type == "timer" and event.id == "end" then
      local best, names = -1, ""
      for player, name in ipairs(game.players) do
        local total = game.state.rolls[player] + game.state.taps[player]
        if total > best then
          best, names = total, name
        elseif total == best then
          names = names .. ", " .. name
        end
      end
      game.finish("Winner: " .. names .. " (" .. best .. " points)")
    end
  end,

  view = function(game)
    if game.finished then return { { type = "scoreboard" } } end
    local blocks = { { type = "countdown", timer = "end", label = "Time left" } }
    if game.dice then table.insert(blocks, { type = "dice", hold = true }) end
    for player, name in ipairs(game.players) do
      table.insert(blocks, { type = "button", id = "tap", label = name .. ": +1", player = player })
    end
    table.insert(blocks, { type = "scoreboard" })
    return blocks
  end,
}
