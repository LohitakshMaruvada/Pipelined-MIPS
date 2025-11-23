#machine code
machine_code = []
def fill_machine_code():
    with open("sorting_machinecode.txt",'r') as file:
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
        self.control_datamem = None
        self.control_writeback = None
        self.alu_output = None
        self.datamem_output = None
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
    pc = f.pc
    ins = f.ins
    v = instruction_decode_output(pc,ins)
    return v

def instruction_execute(v):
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
        v.pc = binary_to_decimal(v.j_address)
        v.control_datamem = -1
        v.control_writeback = -1
    #jal
    elif(v.op_code == "000011"):
        v.j_address = v.j_address + "00"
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
            v.pc = v.pc + 4*imm_decimal
        v.control_datamem = -1
        v.control_writeback= -1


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
    if(v.control_instruction == 1):
        if(v.control_datamem == -1 and v.control_writeback == 1):
            fnw(v,v.rt,v.alu_output)
        if(v.control_datamem == 1 and v.control_writeback ==1):
            fnw(v,v.rt,v.datamem_output)
        if(v.control_writeback == 0 and v.control_datamem == 0):
            fnw(v,v.rt,v.alu_output)
    elif(v.control_instruction == 2):
        fnw(v,v.rd,v.alu_output)

       
#Main code starts here
n = int(input())
fill_machine_code()
fill_instruction_memory(4194304)
pc = 4194304
set_data_mem(n)
counter = 1

while pc<= 4194480:
    print("stage : ",counter)
    counter = counter + 1
    #1st stage
    f1 = instruction_fetch(pc)
    #incrementing pc
    f1.pc += 4
    pc = f1.pc
    #2nd stage
    v1 = instruction_decode(f1)
    #3rd stage
    instruction_execute(v1)
    pc = v1.pc
    #4th stage
    data_memory_stage(v1)
    #5th stage
    reg_writeback(v1)


out_address = 268501216
print("Data Memory")
for x in range(n):
    print(data_memory[out_address])
    out_address = out_address+4 