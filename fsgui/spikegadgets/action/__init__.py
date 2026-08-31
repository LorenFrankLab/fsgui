import fsgui.process
import fsgui.network
import functools
import trodesnetwork
import operator
import time


def generate_statescript(function_num, pre_delay,
                            n_pulses, n_trains,
                            train_interval, sequence_period, primary_stim_pin, pulse_length,
                            delay_enabled, reward_based_trigger_enabled):
    stop_function_num = function_num+1
    go_var = f'f{function_num}go'
    pulse_counter_var = f'f{function_num}PulseCounter'
    train_counter_var = f'f{function_num}TrainCounter'
    lockout_var = f'f{function_num}LockOut'

    go_check = f'{go_var} == 1'
    #here is the first code we need to edit, as we want to seperate based on whether reward is given
    #or whether delay of laser is perscribed
    if reward_based_trigger_enabled:
        sc_check = 'ifStim == 1'
    else:
        sc_check = f'{go_var} == 1'
    #here we set up the delay condition, the delay enabled variable is controling whether we want to delay the laser
    #stimulation when the animal gets a reward it will only delay if the reward is delayed, therefore we check if delay enabled
    if delay_enabled:
        sc_delay_check = 'ifDelay == 1'
        pre_delay_tmp = pre_delay
    #here if delay is not enabled we set the delay check to always true, whether the reward is delayed or not =
    else:
        sc_delay_check=f'{go_var} == 1'
        pre_delay_tmp=0
    sc_no_delay = 'ifDelay == 0'
    # sc_delay_check = 'ifDelay == 1'
    no_delay=0
    # declare spaces
    s2 = '  '
    s4 = s2*2
    s6 = s2*3
    s8 = s2*4
    s10 = s2*5
    s12 = s2*6
    s14 = s2*7
    endl = '\n'

    script = ""
    script += f'int {go_var}' + endl

    # declare and init pulse & train counters and lockout
    # not sure why there is no semicolon on the first one
    script += f'int {pulse_counter_var} = 1' + endl
    script += f'int {train_counter_var} = 1' + endl
    script += f'int {lockout_var} = 0;' + endl

    script += f'function {function_num}' + endl
    script += s2 + f'if ({lockout_var} == 0) do' + endl
    script += s4 + f'{lockout_var} = 1' + endl
    script += s4 + f'{go_var} = 1' + endl
    script += s4 + f'{pulse_counter_var} = 1' + endl
    script += s4 + f'{train_counter_var} = 1' + endl


    # script += s4 + f'if {go_check} && {sc_check} && {sc_delay_check} do in {pre_delay_tmp}' + endl
    script += s4 + f'if {go_check} && {sc_check} do' + endl
    script += s6 + f'if {sc_delay_check} do in {pre_delay}' + endl

    if n_pulses != 0:
        if n_trains == 1: # No extra scheduling
            pass
        else:
            script += s8 +f'while {go_check} && {train_counter_var} <= {n_trains} do every {train_interval}' + endl

    # we're currently only doing one train (multiple pulses) for the delayed stim.
    script += s10 + f'while {go_check} && {pulse_counter_var} <= {n_pulses} do every {sequence_period}' + endl

    script += s12 + f'portout[{primary_stim_pin}]=1' + endl

    script += s12 + f'do in {pulse_length}' + endl
    script += s14 + f'portout[{primary_stim_pin}]=0' + endl
    script += s12 + 'end' + endl
    
    if n_pulses != 0:
        script += s12 + f'{pulse_counter_var} = {pulse_counter_var} + 1' + endl
    
    script += s10 + 'then do' + endl
    script += s12 + f'{pulse_counter_var} = 1' + endl
    # increment the counter unless the value is 0, which corresponds to continuous (infinite) pulses
    if n_pulses != 0 and n_trains > 1:
        script += s12 + f'{train_counter_var} = {train_counter_var} + 1' + endl
    script += s10 + 'end' + endl

    if n_trains == 1: # No extra scheduling
        pass
    else:
        script += s8 + f'then do' + endl
        script += s8 + f'end' + endl
    script += s6 + f'else do' + endl


    if n_pulses != 0:
        if n_trains == 1: # No extra scheduling
            pass
        else:
            script += s8 +f'while {go_check} && {train_counter_var} <= {n_trains} do every {train_interval}' + endl

    script += s10 + f'while {go_check} && {pulse_counter_var} <= {n_pulses} do every {sequence_period}' + endl

    script += s12 + f'portout[{primary_stim_pin}]=1' + endl

    script += s12 + f'do in {pulse_length}' + endl
    script += s14 + f'portout[{primary_stim_pin}]=0' + endl
    script += s12 + 'end' + endl
    if n_pulses != 0:
        script += s12 + f'{pulse_counter_var} = {pulse_counter_var} + 1' + endl


    script += s10 + 'then do' + endl
    script += s12 + f'{pulse_counter_var} = 1' + endl

    # increment the train counter unless the value is 0, which corresponds to continuous (infinite) pulses
    if n_pulses != 0 and n_trains > 1:

        script += s12 + f'{train_counter_var} = {train_counter_var} + 1' + endl
    script += s10 + 'end' + endl
    if n_trains == 1: # No extra scheduling
        pass
    else:
        script += s8 + f'then do' + endl
        script += s8 + f'end' + endl
    script += s6 + 'end' + endl

    # end the second if
    script += s4 + 'end' + endl
    # reset the lock out
    script += s4 + f'{lockout_var} = 0' + endl
    # end the first if
    script += s2 + 'end' + endl

    # end the action triggering function
    script += 'end;' + endl

    # declare the stop function
    script += endl
    script += f'function {stop_function_num}' + endl
    script += s2 + f'{go_var} = 0' + endl
    script += s2 + f'portout[{primary_stim_pin}]=0' + endl
    script += 'end;' + endl



    return script

def build_shortcut_command(
        pipe_map,
        filter_tree,
        network_location,
        lockout_time,
        n_trains,
        on_funct_num,
        action_enabled,
        off_when_false,
        delay_enabled,
        reward_based_trigger_enabled,
        condition_tree=None,
        off_funct_num=None,
    ):


    def setup(reporter, data):
        # setup each value
        data['sub_values'] = {
            sub_name: False
            for sub_name in pipe_map.keys()
        }

        data['trodes_sender'] = trodesnetwork.ServiceConsumer('trodes.hardware', server_address = f'{network_location.address}:{network_location.port}')

        # live updated variables
        data['action_enabled'] = action_enabled
        data['off_when_false'] = off_when_false

        # runtime variables
        data['last_triggered'] = 0
        data['currently_triggered'] = False

        if data['off_when_false']:
            assert off_funct_num is not None

    def workload(connection, publisher, reporter, data):
        triggered = 0

        # update live variables
        if connection.pipe_poll(timeout = 0):
            msg_tag, msg_data = connection.pipe_recv()
            if msg_tag == 'update':
                msg_varname, msg_value = msg_data
                # update the variable
                data[msg_varname] = msg_value

                if data['off_when_false']:
                    assert off_funct_num is not None

            '''
            # for reporter/visualization
            testT = time.time()
            if (testT % 0.01 <= 1e-3): #update rate is 100Hz, will plot 1000 samples in each hit
                if triggered == 1:
                    reporter.send({
                        'OUTPUT_trigger': 1,
                        'OUTPUT_timestamp': data['last_triggered']
                        })
                else:
                    reporter.send({
                        'OUTPUT_trigger': 0,
                        'OUTPUT_timestamp': time.time()
                        })
            '''

 
        # loop updates all of the sub_values from pipe
        for sub_name, source_pipe in pipe_map.items():
            if source_pipe.poll(timeout=0):
                value = source_pipe.recv()
                data['sub_values'][sub_name] = value

        def evaluate_node(node, data):
            if 'gate' == node['data']['type']:
                if 'gate-and' == node['data']['value']:
                    return functools.reduce(operator.and_, map(lambda n: evaluate_node(n, data), node['children']))
                elif 'gate-or' == node['data']['value']:
                    return functools.reduce(operator.or_, map(lambda n: evaluate_node(n, data), node['children']))
                elif 'gate-nand' == node['data']['value']:
                    return not functools.reduce(operator.and_, map(lambda n: evaluate_node(n, data), node['children']))
            elif 'filter' == node['data']['type']:
                value = data['sub_values'][node['data']['value']]
                return value
            else:
                raise ValueError('evaluate error: {}'.format(node))

        evaluation = evaluate_node(filter_tree, data) if filter_tree is not None else False

        # by default the condition is True
        condition = evaluate_node(condition_tree, data) if condition_tree is not None else True

        evaluation = evaluation and condition

        
        
        
        if data['action_enabled']:
            if evaluation:
                currentTime = time.time()
                if currentTime > data['last_triggered'] + lockout_time / 1000.0:
                    # we passed lockout time
                        
                        data['trodes_sender'].request([
                            'tag',
                            'HRSCTrig',
                            {'fn': on_funct_num}
                        ])
                        #print('trigger time delta')
                        data['last_triggered'] = time.time()
                        #print(time.time() - currentTime)

                        triggered = 1
                        reporter.send({
                            'OUTPUT_trigger': 1,
                            'OUTPUT_timestamp': data['last_triggered']
                        })
                else:
                    #triggered = 0
                    pass
            else:
                if triggered == 1: #if condition is suddenly not true, sent suppress
                    if off_funct_num is not None:
                        data['trodes_sender'].request([
                                'tag',
                                'HRSCTrig',
                                {'fn': off_funct_num}])
                else:
                    currentTime = time.time()
                triggered = 0
        elif not data['action_enabled']:
            if triggered == 1:
                currentTime = time.time()
                if off_funct_num is not None:
                    data['trodes_sender'].request([
                            'tag',
                            'HRSCTrig',
                            {'fn': off_funct_num}
                    ])
                triggered = 0              

                

        '''
        if data['action_enabled']:
            if evaluation:
                if data['currently_triggered']:
                    if time.time() > data['last_triggered'] + lockout_time / 1000.0:
                        # we passed lockout time
                        data['trodes_sender'].request([
                            'tag',
                            'HRSCTrig',
                            {'fn': on_funct_num}
                        ])
                        data['last_triggered'] = time.time()
                        data['currently_triggered'] = True
                    else:
                        # we're in lockout, so we must wait
                        pass
                elif not data['currently_triggered']:
                    # we passed lockout time
                    data['trodes_sender'].request([
                        'tag',
                        'HRSCTrig',
                        {'fn': on_funct_num}
                    ])
                    data['last_triggered'] = time.time()
                    data['currently_triggered'] = True
            elif not evaluation:
                if data['currently_triggered']:
                    if time.time() > data['last_triggered'] + lockout_time / 1000.0:
                        # action already ended, no need to shut off
                        data['currently_triggered'] = False
                        data['last_triggered'] = None

                    if not condition or data['off_when_false'] and off_funct_num is not None:
                        data['trodes_sender'].request([
                            'tag',
                            'HRSCTrig',
                            {'fn': off_funct_num}
                        ])
                        data['currently_triggered'] = False
                        data['last_triggered'] = None

        elif not data['action_enabled']:
            # we're disabled, so we want to check
            if data['currently_triggered']:
                if time.time() > data['last_triggered'] + lockout_time / 1000.0:
                    # action already ended, no need to shut off
                    data['currently_triggered'] = False
                    data['last_triggered'] = None
                else:
                    # we shut off when the action is disabled
                    if off_funct_num is not None:
                        data['trodes_sender'].request([
                            'tag',
                            'HRSCTrig',
                            {'fn': off_funct_num}
                        ])
                    data['currently_triggered'] = False
                    data['last_triggered'] = None
        '''

    return fsgui.process.build_process_object(setup, workload)
