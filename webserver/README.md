# Local drawer workshop

Run `python webserver/app.py` from the checkout after following [BUILD.md](../BUILD.md). Open [Layered modules](http://127.0.0.1:5703/planner/) for a double-sided plywood cabinet or [Laser cut](http://127.0.0.1:5703/planner/laser) for a continuous sheet.

The modular planner takes a name, pot size and counts per face. A preview calculates timber sizes and printed quantities without writing files. **Save & build files** saves the definition and runs make-all locally. Leave the server running while it renders and slices. Reopen the named setup to see the downloads. See [the planning guide](../ARRAY_PLANNER.md) for measurements and assembly.

[Workshop route tests](../tests/test_modular_wrap.py) and [laser tests](../tests/test_array_planner.py) run with `python -m unittest discover -s tests`. The former general parts browser is in [history](../history/v210_flat/webserver/README.md).
