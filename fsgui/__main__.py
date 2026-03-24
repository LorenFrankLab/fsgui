import sys
import logging
import functools

import fsgui.application
import fsgui.config
import fsgui.filter
import fsgui.simulation
import fsgui.spikegadgets.trodes as trodes
import fsgui.spikegadgets
import qtapp
import qtgui

if __name__ == "__main__":
    try:
        args = trodes.TrodesSpawnArgParser().parse_args(sys.argv)
        network = trodes.TrodesNetworkLocation(
            args['serverAddress'],
            args['serverPort']
        )
    except Exception as e:
        logging.warning('command line arguments were not found, using default network location')
        network = trodes.TrodesNetworkLocation("tcp://127.0.0.1", 49152)

    qtgui.run_qt_app(functools.partial(
        qtapp.window.FSGuiWindow,
        sys.argv,
        node_providers = [
            fsgui.spikegadgets.SpikeGadgetsNodeProvider(network_location=network),
            fsgui.filter.FilterProvider(),
            fsgui.simulation.SimulationNodeProvider(),
        ],
    ))
