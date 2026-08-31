import multiprocessing as mp
import fsgui.process
import fsgui.node
import trodesnetwork
import trodesnetwork
from trodesnetwork import trodes
from trodesnetwork import socket
import fsgui.spikegadgets.action.shortcut
import functools
import operator
import time
import threading
class DigitalPulseWaveActionType(fsgui.node.NodeTypeObject):
    def __init__(self, type_id, network_location):
        super().__init__(
            type_id=type_id,
            node_class='action',
            name='Digital Pulsetrain',
            datatype=None,
            default= {
                'type_id': type_id,
                'instance_id': '',
                'nickname': 'Digital Pulsetrain',
                'trigger_id': None,
                'condition_id': None,
                'pulseLength': 1,
                'nPulses': 1,
                'preDelay': 0,
                'sequencePeriod': 100,
                'sequenceFrequency': 10,
                'autoSettle': True,
                'nOutputTrains': 1,
                'trainInterval': 1000,
                'primaryBit': 1,
                'biphasic': False,
                'secondaryBit': 1,
                'lockout_time': 0,
                'functNum': 0,
                'action_enabled': False,
                'off_when_false': False,
                'delay_enabled': False,
                'reward_based_trigger_enabled': False,
                'ifdelay_reset': False,
            }
        )

        self.network_location = network_location

    def get_gui_config(self):
        return [
            {
                'type': 'checkbox',
                'name': 'action_enabled',
                'label': 'enabled',
                'checked': 'start',
                'unchecked': 'stop',
            },
            {
                'type': 'checkbox',
                'name': 'delay_enabled',
                'label': 'delay',
                'checked': True,
                'unchecked': False,
            },
            {
                'type': 'checkbox',
                'name': 'reward_based_trigger_enabled',
                'label': 'reward_based_trigger',
                'checked': True,
                'unchecked': False,
            },
            {
                'type': 'checkbox',
                'name': 'off_when_false',
                'label': 'Turn off when false',
                'checked': True,
                'unchecked': False,
            },
            {
                'type': 'checkbox',
                'name': 'ifdelay_reset',
                'label': 'ifdelay reset',
                'checked': True,
                'unchecked': False,
            },
        ]
    def write_template(self, config = None):
        if config is None:
            config = self.default()
        return [
            {
                'name': 'type_id',
                'type': 'hidden',
                'default': config['type_id'],
            },
            {
                'name': 'instance_id',
                'type': 'hidden',
                'default': config['instance_id'],
            },
            {
                'label': 'Nickname',
                'name': 'nickname',
                'type': 'string',
                'default': config['nickname'],
                'tooltip': 'This is the name the source is displayed as in menus.',
            },
            {
                'label': 'Trigger',
                'name': 'trigger_id',
                'type': 'node:tree',
                'default': config['trigger_id'],
                'tooltip': 'Filter expression that can trigger the action',
            },
            {
                'label': 'Condition',
                'name': 'condition_id',
                'type': 'node:tree',
                'default': config['condition_id'],
                'tooltip': 'Filter expression that is required for action to carry out and when False, the action is stopped',
            },
            {
                'label': 'Pulse length',
                'name': 'pulseLength',
                'type': 'integer',
                'lower': 1,
                'upper': 500,
                'default': config['pulseLength'],
                'units': 'ms',
                'tooltip': 'Length in milliseconds of each pulse in pulse sequence.'
            },
            {
                'label': '# of Pulses',
                'name': 'nPulses',
                'type': 'integer',
                'lower': 0,
                'upper': 10000,
                'default': config['nPulses'],
                'tooltip': 'Number of pulses in pulse sequence.'
            },
            {
                'label': 'Pre Delay',
                'name': 'preDelay',
                'type': 'integer',
                'lower': 0,
                'upper': 1000,
                'default': config['preDelay'],
                'units': 'ms',
                'tooltip': 'Time before first pulse',
            },
            {
                'label': 'Period',
                'name': 'sequencePeriod',
                'type': 'integer',
                'lower': 1,
                'upper': 5000,
                'decimals': 0,
                'default': config['sequencePeriod'],
                'units': 'ms',
                'tooltip': 'Period of pulses in pulse sequence.',
            },
            {
                'label': 'Number of output trains',
                'name': 'nOutputTrains',
                'type': 'integer',
                'lower': 0,
                'upper': 200,
                'default': config['nOutputTrains'],
                'tooltip': 'Number of output sequences to trigger before returning; Set to 0 for continuous trains',
                'special': 'Inf.',
            },
            {
                'label': 'Inter-train Interval',
                'name': 'trainInterval',
                'type': 'integer',
                'lower': 100,
                'upper': 60000,
                'default': config['trainInterval'],
                'units': 'ms',
                'tooltip': 'Time in milliseconds from the onset of one pulse/pulse sequence to the onset of the next.',
            },
            {
                'label': 'Primary pin',
                'name': 'primaryBit',
                'type': 'integer',
                'lower': 1,
                'upper': 64,
                'default': config['primaryBit'],
                'tooltip': 'Output pin (range 1 - 64) to stimulate. For biphasic triggering, this is the first pin '
                           'triggered.', 
            },
            {
                'label': 'Lockout time',
                'name': 'lockout_time',
                'type': 'integer',
                'lower': 0,
                'upper': 100000,
                'default': config['lockout_time'],
                'tooltip': 'Time in milliseconds to wait before triggering again.',
            },
            {
                'label': 'Function number',
                'name': 'functNum',
                'type': 'integer',
                'lower': 0,
                'upper': 32,
                'default': config['functNum'],
                'tooltip': 'StateScript function number to run.',
            },
            {
                'label': 'Enabled',
                'name': 'action_enabled',
                'type': 'boolean',
                'default': config['action_enabled'],
                'live_editable': True,
                'tooltip': 'Whether or not the action is enabled.',
            },
            {
                'label': 'Turn off when false',
                'name': 'off_when_false',
                'type': 'boolean',
                'default': config['off_when_false'],
                'live_editable': True,
                'tooltip': 'Whether or not the stimulation is shut off when false.',
            },
            {
                'label': 'delay',
                'name':'delay_enabled',
                'type':'boolean',
                'live_editable':True,
                'default':config['delay_enabled'],
                'tooltip':'check for whether need delay after cetain event',

            },
            {
                'label': 'reward_based_trigger',
                'name':'reward_based_trigger_enabled',
                'type':'boolean',
                'live_editable':True,
                'default':config['reward_based_trigger_enabled'],
                'tooltip':'if set true, laser will be triggered only when agent is rewarded',
            },
            {
                'label': 'ifdelay reset',
                'name': 'ifdelay_reset',
                'type': 'boolean',
                'live_editable': True,
                'default': config['ifdelay_reset'],
                'tooltip': 'if set true, ifdelay will be reset after certain condition',
            }
        ]
    
    def build(self, config, address_map):
    # send the script
    # consumer = trodesnetwork.ServiceConsumer('statescript.service', server_address=f'{self.network_location.address}:{self.network_location.port}')
    # consumer.request({...})

        sscClient = trodesnetwork.StateScriptClient(
            server_address=f'{self.network_location.address}:{self.network_location.port}'
        )

    # Start the thread that monitors incoming messages. You only need to do this if you want to monitor the messages. 
    # Commands will work without it
    # sscClient.open()

    # Send a statescript command
        sscClient.send(fsgui.spikegadgets.action.generate_statescript(
            function_num=config['functNum'],
            pre_delay=config['preDelay'],
            n_pulses=config['nPulses'],
            n_trains=config['nOutputTrains'],
            train_interval=config['trainInterval'],
            sequence_period=config['sequencePeriod'],
            primary_stim_pin=config['primaryBit'],
            pulse_length=config['pulseLength'],
            delay_enabled=config['delay_enabled'],
            reward_based_trigger_enabled=config['reward_based_trigger_enabled'],
            delay_reset=config['ifdelay_reset']
        ))

        return fsgui.spikegadgets.action.build_shortcut_command(
            pipe_map=address_map,
            filter_tree=config['trigger_id'],
            network_location=self.network_location,
            lockout_time=config['lockout_time'],
            n_trains=config['nOutputTrains'],
            on_funct_num=config['functNum'],
            action_enabled=config['action_enabled'],
            off_when_false=config['off_when_false'],
            off_funct_num=config['functNum'] + 1,
            condition_tree=config['condition_id'],
            delay_enabled=config['delay_enabled'],
            reward_based_trigger_enabled=config['reward_based_trigger_enabled'],
            delay_reset=config['ifdelay_reset']
        )
        
                # send the script
#        consumer = trodesnetwork.ServiceConsumer('statescript.service', server_address = #f'{self.network_location.address}:{self.network_location.port}')
#        consumer.request({
#            'command': fsgui.spikegadgets.action.generate_statescript(
#                function_num=config['functNum'],
#                pre_delay=config['preDelay'],
#                n_pulses=config['nPulses'],
#                n_trains=config['nOutputTrains'],
#                train_interval=config['trainInterval'],
#                sequence_period=config['sequencePeriod'],
#                primary_stim_pin=config['primaryBit'],
#                pulse_length=config['pulseLength'],
#                delay_enabled=config['delay_enabled'],
#                reward_based_trigger_enabled=config['reward_based_trigger_enabled']
#            ),
#        })
