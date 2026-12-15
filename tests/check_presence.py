"""Run from the repository root without starting Discord or Steam."""
import ast, json, re
from pathlib import Path
from os.path import dirname, abspath
from unittest.mock import Mock, mock_open

tree = ast.parse(Path("main.py").read_text())
tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef)
             and f.name in {"getGameDiscordID", "removeChars", "replaceRomanNumerals"}]
exec(compile(tree, "main.py", "exec"))

def check(data, expected, *, status=200, custom=False, local=False):
    global gameName, gameSteamID, isPlayingSteamGame, isPlayingLocalGame, exists, open
    global makeWebRequest, log, error, defaultAppID, defaultLocalAppID, appID
    gameName, gameSteamID = "Game 7", "42"
    isPlayingSteamGame, isPlayingLocalGame = not local, local
    defaultAppID, defaultLocalAppID, appID = "default", "local", None
    exists = lambda path: custom
    open = mock_open(read_data='{"Game 7":"custom"}')
    log = error = Mock()
    reply = Mock(status_code=status)
    if data is ValueError:
        reply.json.side_effect = ValueError
    else:
        reply.json.return_value = data
    makeWebRequest = Mock(return_value="error" if data == "error" else reply)
    getGameDiscordID()
    assert appID == expected, (data, appID, expected)
    assert makeWebRequest.call_count == (5 if data == "error" else 1)
    makeWebRequest.assert_called_with("https://discord.com/api/v10/applications/detectable")

sku = [{"distributor":"steam","id":42}]
game = dict(name="Other", id="sku", third_party_skus=sku)
exact = dict(name="Game 7", id="exact")
check([game], "custom", custom=True)
check([None, dict(third_party_skus=sku), exact, game], "sku")
check([dict(name="Other", id="alias", aliases=[None,"Game 7"])], "alias")
check([dict(name="Game VII", id="roman")], "roman")
check([exact], "exact")
check({}, "default")
check(ValueError, "local", local=True)
check([game], "default", status=503)
check("error", "default")
check({}, "custom", custom=True)
print("10 checks passed")
