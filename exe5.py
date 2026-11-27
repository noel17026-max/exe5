class Body:  
    def __init__(self, mass, heat_capacity, temperature):  
        if mass <= 0:  
            raise ValueError("Mass must be greater than 0")
        if heat_capacity <= 0: 
            raise ValueError("Heat capacity must be greater than 0")
        if temperature < 0:  
            raise ValueError("Temperature must be 0 or higher")



