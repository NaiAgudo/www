class DBError(Exception):
    """Error genérico de acceso a la base de datos."""


class DBConnectionError(DBError):
    """No se ha podido conectar con la base de datos."""


class DBQueryError(DBError):
    """Ha fallado una consulta contra la base de datos."""