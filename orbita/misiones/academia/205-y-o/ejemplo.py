tiene_casco = True
tiene_traje = False
print(tiene_casco and tiene_traje)   # las dos: False
print(tiene_casco or tiene_traje)    # al menos una: True
print(not tiene_traje)               # al revés: True
if tiene_casco and not tiene_traje:
    print("Te falta el traje")
