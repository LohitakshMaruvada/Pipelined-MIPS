#machine code
machine_code = []
def fill_machine_code():
    with open("fibo.txt",'r') as file:
        for line in file: 
            machine_code.append(line.strip())

reg_memory = {'00000': 0, '00001': 0, '00010': 0, '00011': 0, '00100': 0, '00101': 0, '00110': 0, '00111': 0, '01000': 0, '01001': 0, '01010': 0, '01011': 0, '01100': 0, '01101': 0, '01110': 0, '01111': 0, '10000': 0, '10001': 0, '10010': 0, '10011': 0, '10100': 0, '10101': 0, '10110': 0, '10111': 0, '11000': 0, '11001': 0, '11010': 0, '11011': 0, '11100': 0, '11101': 0, '11110': 0, '11111': 0}

#instruction and data memory separated
instruction_memory = {}
data_memory = {}
def fill_instruction_memory(sa):    
    starting_address = sa
    for x in machine_code:
        instruction_memory.update({starting_address : x})
        starting_address = starting_address + 4
#some functions required for execute stage
def num_to_binary(num):
    if num == 0:
        return "0"
    binary_representation = ""
    while num > 0:
        remainder = num % 2
        binary_representation = str(remainder) + binary_representation
        num = num // 2
    return binary_representation  
def binary_to_decimal(binary_str):
    binary_str = str(binary_str)
    try:
        decimal_num = int(binary_str, 2)
        return decimal_num
    except ValueError:
        return "Invalid binary input"
def twos_complement(binary_str):
    inverted_str = ''.join('1' if bit == '0' else '0' for bit in binary_str)
    carry = 1
    twos_comp_str = ''
    for bit in reversed(inverted_str):
        if carry == 1:
            if bit == '0':
                twos_comp_str = '1' + twos_comp_str
                carry = 0
            else:
                twos_comp_str = '0' + twos_comp_str
                carry = 1
        else:
            twos_comp_str = bit + twos_comp_str
    return twos_comp_str

def set_data_mem(n):
    reg_memory['01001'] = n #t1 = n
    reg_memory['01010'] = 268501184 #t2 = input array
    reg_memory['01011'] = 268501216 #t3 = output array
    in_address = 268501184
    out_address = 268501216
    for i in range(n):
        data_memory[in_address] = 0
        data_memory[out_address] = 0
        in_address = in_address + 4
        out_address = out_address+4
    in_address = 268501184
    out_address = 268501216    
    for x in range(n):
        a = int(input())
        data_memory[in_address] = a
        in_address = in_address+4

class instruction_fetch_output:
    def __init__(self,pc):
        self.pc = pc
        self.ins = instruction_memory[pc]

#creates object with output of instruction decode stage
class instruction_decode_output:
    def __init__(self,pc,ins):
        self.pc = pc
        self.ins = ins
        self.op_code = ins[0:6]
        self.rs = None
        self.rt = None
        self.control_datamem = None
        self.control_writeback = None
        self.alu_output = None
        self.jump = False
        self.flush = False
        self.datamem_output = None
        #r type instructions
        if(ins[0:6] == '000000' or ins[0:6] == '011100'):
            self.rs = ins[6:11]
            self.rt = ins[11:16]
            self.rd = ins[16:21]
            self.shamt = ins[21:26]
            self.func = ins[26:32]
            self.control_instruction = 2
            self.address = self.rd
        #j type instruction    
        elif(ins[0:6] == "000010"):
            self.j_address = ins[6:32]
            self.control_instruction = 3 
        #jal type
        elif(ins[0:6] == "000011"):
            self.j_address = ins[6:32]
            self.control_instruction = 3    
        #i type    
        else:
            self.rs = ins[6:11]
            self.rt = ins[11:16]
            self.immediate = ins[16:32]
            self.control_instruction = 1 
            self.address = self.rt
            
#5 stages of pipelining
#machine_code[],instruction_memory{},data_memory{},reg_memory{}
#op_code,rs,rt,rd,shamt,func,immediate,control_instruction
def instruction_fetch(pc):
    return instruction_fetch_output(pc)

def instruction_decode(f):
    v = instruction_decode_output(f.pc,f.ins)
    return v

def instruction_execute(v):
    if v.flush == True:
        return
    #addi rt = rs + signimm, lw rs,rt,imm , sw rs,rt,imm
    if(v.op_code == "001000" or v.op_code == "100011" or v.op_code == "101011"):
        sign = v.immediate[0] #sign = 0 if imm is +ve
        imm_decimal = -1
        rs_value_decimal = reg_memory[v.rs]
        #rs_value_decimal = binary_to_decimal(rs_value) #rs_value should be string
        if(sign == '0'): 
            imm_decimal = binary_to_decimal(v.immediate[1:16])
        elif(sign == '1'):
            twoscomple = twos_complement(v.immediate[1:16])
            imm_decimal = binary_to_decimal(twoscomple)
            imm_decimal = imm_decimal*(-1)
        if(v.op_code == "001000"):
            v.control_datamem = -1
            v.control_writeback = 1
        elif(v.op_code == "100011"):
            v.control_datamem = 1
            v.control_writeback = 1
        elif(v.op_code == "101011"):
            v.control_datamem = 0
            v.control_writeback = 0  
        v.alu_output = rs_value_decimal + int(imm_decimal) #here before adding convert rs into decimal
    #add rs,rt,rd
    elif(v.op_code == "000000" and v.func == "100000"):
        rs_value_decimal = reg_memory[v.rs]
        rt_value_decimal = reg_memory[v.rt]
        v.control_datamem = -1
        v.control_writeback = 1
        v.alu_output = rs_value_decimal+rt_value_decimal
    #slt rs,rt,rd
    elif(v.op_code == "000000" and v.func == "101010"):
        rs_value_decimal = reg_memory[v.rs]
        rt_value_decimal = reg_memory[v.rt]
        v.control_datamem = -1
        v.control_writeback = 1
        if(rs_value_decimal<rt_value_decimal):
            v.alu_output = 1
        else:
            v.alu_output = 0
    #beq rs,rt,immdeiate
    elif (v.op_code == "000100"):
        sign = v.immediate[0]
        imm_decimal = -1
        if(sign == '0'): 
            imm_decimal = binary_to_decimal(v.immediate[1:16])
        if(sign == '1'):
            twoscomple = twos_complement(v.immediate[1:16])
            print('twoscomple :',twoscomple)
            imm_decimal = binary_to_decimal(twoscomple)
            imm_decimal = imm_decimal*(-1)
        rt_value_decimal = reg_memory[v.rt]
        rs_value_decimal = reg_memory[v.rs]
        if(rs_value_decimal == rt_value_decimal):
            v.jump = True
            v.pc = v.pc + imm_decimal*4 
        v.control_datamem = -1
        v.control_writeback = -1
    #mul rs,rt,rd ,rd = rs*rt     
    elif(v.op_code == "011100"):
        rt_value_decimal = reg_memory[v.rt]
        rs_value_decimal = reg_memory[v.rs]
        #rt_value_decimal = binary_to_decimal(rt_value)
        v.control_writeback = 1
        v.control_datamem = -1
        v.alu_output = rs_value_decimal*rt_value_decimal
    #jump 
    elif(v.op_code == "000010"):
        v.j_address = v.j_address + "00"
        v.jump = True
        v.pc = binary_to_decimal(v.j_address)
        v.control_datamem = -1
        v.control_writeback = -1
    #jal
    elif(v.op_code == "000011"):
        v.j_address = v.j_address + "00"
        v.jump = True
        v.pc = binary_to_decimal(v.j_address)
        v.control_datamem = -1
        v.control_writeback = -1    
    #bne rs,rt,imm 
    elif(v.op_code == "000101"):
        #global pc
        sign = v.immediate[0]
        imm_decimal = None
        if(sign == '0'): 
            imm_decimal = binary_to_decimal(v.immediate[1:16])
        elif(sign == '1'):
            twoscomple = twos_complement(v.immediate[1:16])
            imm_decimal = binary_to_decimal(twoscomple)
            imm_decimal = imm_decimal*(-1)
        rt_value_decimal = reg_memory[v.rt]
        rs_value_decimal = reg_memory[v.rs]
        #rt_value_decimal = binary_to_decimal(rt_value)
        if(rs_value_decimal!=rt_value_decimal):
            v.jump = True
            v.pc = v.pc + 4*imm_decimal
        v.control_datamem = -1
        v.control_writeback= -1

#data memory
def fn(v,address):
    '''this is the actual data memory stage step, outer function will determine when this function will be used'''
    control = v.control_datamem
    result = v.alu_output
    if(control == 1):
        v.datamem_output = data_memory[result]
    elif(control ==0):
        data_memory[result] = reg_memory[address]
        print('data memory',result,data_memory[result])
        v.datamem_output = None
def data_memory_stage(v):
    if v.flush == True:
        return
    if(v.control_instruction == 1):
        if(v.control_datamem == 1 and v.control_writeback==1):
            fn(v,v.rt)
        if(v.control_writeback==0 and v.control_datamem==0):
            fn(v,v.rt)
    elif(v.control_instruction==2):
        fn(v,v.rd)

#write back
def fnw(v,reg,result):
    control = v.control_writeback
    if(control == 1):
        reg_memory[reg] = result
        print('reg and result :',reg,result)
def reg_writeback(v):
    if v.flush == True:
        return
    if(v.control_instruction == 1):
        if(v.control_datamem == -1 and v.control_writeback == 1):
            fnw(v,v.rt,v.alu_output)
        if(v.control_datamem == 1 and v.control_writeback ==1):
            fnw(v,v.rt,v.datamem_output)
        if(v.control_writeback == 0 and v.control_datamem == 0):
            fnw(v,v.rt,v.alu_output)
    elif(v.control_instruction == 2):
        fnw(v,v.rd,v.alu_output)

#reg file reads occur in stage 2(ID) and writes in stage 5(WB)
#va decode vb ex/mem
def hazard_detect(va,vb):
    '''va in decode stage vb in later stage'''
    if(vb.jump == True):
        return True
    #r type opcodes
    if(vb.op_code=='000000' or vb.op_code=='011100'):
        if vb.rd==va.rs or vb.rd==va.rt:
            return True
    #v1 is i type and v2 is r or i type
    elif vb.rt==va.rs:
        return True
    #v1 is i type and v2 is r type
    elif vb.rt==va.rt:
        return True
    return False

#v1 is in decode and v2 is execute or mem 
#stage and v3 is execute step in case of mem
def stall(v1,v2,stage,v3=None):
    if(stage == 'mem'):
        #count += 2
        print('1 stall stage(mem)')
        reg_writeback(v2)
        data_memory_stage(v3)
        reg_writeback(v3)
        v1.flush = True
    elif(stage == 'exe'):
        print('2 stall stage(exe)')
        data_memory_stage(v2)
        reg_writeback(v2)
        v1.flush = True
    elif(stage == 'jump'):
        print('2 stall stage(jump)')
        data_memory_stage(v2)
        reg_writeback(v2)

    

#Main code starts here
n = int(input())
fill_machine_code()
pc = 4194380
fill_instruction_memory(pc)
pc_init = 0
pc_end = 4194480
pc_end += 4
set_data_mem(n)
global counter
counter = 1
final_f = None
final_v = None
final_v_dec = None
final_v_exe = None
final_v_mem = None
while 1:
    #1st cycle
    print('stage :',counter)
    counter += 1
    f1 = instruction_fetch(pc)
    print('pc',pc-pc_init)
    pc += 4
    if(pc >= pc_end):
        final_f = f1
        break

    #2nd cycle
    print('stage :',counter)
    counter += 1
    f2 = instruction_fetch(pc)
    print('pc',pc-pc_init)
    v1 = instruction_decode(f1)
    pc += 4
    if(pc >= pc_end):
        final_f = f2
        final_v_dec = v1
        break
    
    #3rd cycle
    print('stage :',counter)
    counter += 1
    f3 = instruction_fetch(pc)
    print('pc',pc-pc_init)
    v2 = instruction_decode(f2)
    instruction_execute(v1)
    pc = v1.pc
    #stall
    if hazard_detect(v2,v1):
        if(v1.jump == True):
            counter += 2
            stall(v2,v1,'jump')
            pc = v1.pc - 4
            #pc = v1.pc
            f3 = instruction_fetch(pc)
            print('pc',pc-pc_init)
            v2.flush = True
        else:
            counter += 2
            stall(v2,v1,'exe')
            pc -= 4

    pc += 4
    if(pc >= pc_end):
        final_f = f3
        final_v_dec = v2
        final_v_exe = v1
        break
    
    #4th cycle
    print('stage :',counter)
    counter += 1
    f4 = instruction_fetch(pc)
    print('pc',pc-pc_init)
    v3 = instruction_decode(f3)
    instruction_execute(v2)
    pc = v2.pc
    data_memory_stage(v1)

    if hazard_detect(v3,v2):
        if(v2.jump == True):
            counter += 2
            stall(v3,v2,'jump')
            #pc = v2.pc - 4
            pc = v2.pc
            f4 = instruction_fetch(pc)
            print('pc',pc-pc_init)
            v3.flush = True
        else:
            counter += 2
            stall(v3,v2,'exe')
            pc -= 4
    if hazard_detect(v3,v1):
        counter += 1
        stall(v3,v1,'mem',v2)
        pc -= 4

    pc += 4
    if(pc >= pc_end):
        final_f = f4
        final_v_dec = v3
        final_v_exe = v2
        final_v_mem = v1
        break
    
    #5th cycle
    print('stage :',counter)
    counter += 1
    f5 = instruction_fetch(pc)
    print('pc',pc-pc_init)
    v4 = instruction_decode(f5)
    instruction_execute(v3)
    pc = v3.pc
    data_memory_stage(v2)
    reg_writeback(v1)

    if hazard_detect(v4,v3):
        if(v3.jump == True):
            counter += 2
            stall(v4,v3,'jump')
            pc = v3.pc - 4
            f5 = instruction_fetch(pc)
            print('pc',pc-pc_init)
            v4.flush = True
        else:
            counter += 2
            stall(v4,v3,'exe')
            pc -= 4
    if hazard_detect(v4,v2):
        counter += 1
        stall(v4,v2,'mem',v3)
        pc -= 4

    pc += 4
    if(pc >= pc_end):
        final_f = f5
        final_v_dec = v4
        final_v_exe = v3
        final_v_mem = v2
        break

    while 1:
        print('stage :',counter)
        counter += 1
        f6 = instruction_fetch(pc)
        print('pc',pc-pc_init)
        v5 = instruction_decode(f6)
        instruction_execute(v4)
        pc = v4.pc
        data_memory_stage(v3)
        reg_writeback(v2)
        
        if hazard_detect(v5,v4):
            if(v4.jump == True):
                counter += 2
                stall(v5,v4,'jump')
                pc = v4.pc - 4
                f6 = instruction_fetch(pc)
                print('pc',pc-pc_init)
                v5.flush = True
            else:
                counter += 2
                stall(v5,v4,'exe')
                pc -= 4
        if hazard_detect(v5,v3):
            counter += 1
            stall(v5,v3,'mem',v4)
            pc -= 4
        
        pc += 4
        if(pc >= pc_end):
            final_f = f6
            final_v_dec = v5
            final_v_exe = v4
            final_v_mem = v3
            break
        v2 = v3
        v3 = v4
        v4 = v5     
    break

pc += 4
print('stage :',counter)
counter += 1
final_v = instruction_decode(final_f)
instruction_execute(final_v_dec)
pc = final_v_dec.pc
data_memory_stage(final_v_exe)
reg_writeback(final_v_mem)

if hazard_detect(final_v,final_v_dec):
    if(final_v_dec.jump == True):
        counter += 2
        stall(final_v,final_v_dec,'jump')
        pc = final_v_dec.pc - 4
        #no more fetches
    else:    
        counter += 2
        stall(final_v,final_v_dec,'exe')
        pc -= 4
if hazard_detect(final_v,final_v_exe):
    counter += 1
    stall(final_v,final_v_exe,'mem',final_v_dec)
    pc -= 4

pc += 4
print('stage :',counter)
counter += 1
instruction_execute(final_v)
pc = final_v.pc
data_memory_stage(final_v_dec)
reg_writeback(final_v_exe)

pc += 4
print('stage :',counter)
counter += 1
data_memory_stage(final_v)
reg_writeback(final_v_dec)

pc += 4
print('stage :',counter)
counter += 1
reg_writeback(final_v)

out_address = 268501216
print("Data Memory")
for x in range(n):
    print(data_memory[out_address])
    out_address = out_address+4 