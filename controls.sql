CREATE TABLE commands (key TEXT PRIMARY KEY, action TEXT, caption TEXT);
INSERT INTO commands VALUES
  ('space', 'pause', 'Пауза'),
  ('Up', 'faster', 'Темп выше'),
  ('Down', 'slower', 'Темп ниже'),
  ('Left', 'backward', 'Дождь вверх'),
  ('Right', 'forward', 'Дождь вниз'),
  ('Tab', 'palette', 'Новая палитра'),
  ('Return', 'burst', 'Салют'),
  ('BackSpace', 'alphabet', 'Новый алфавит'),
  ('Home', 'reset', 'Исходный режим');
