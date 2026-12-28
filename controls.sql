CREATE TABLE commands (key TEXT PRIMARY KEY, action TEXT, caption TEXT);
INSERT INTO commands VALUES
  ('Pause', 'pause', 'Пауза'),
  ('Up', 'faster', 'Темп выше'),
  ('Down', 'slower', 'Темп ниже'),
  ('Left', 'backward', 'Дождь вверх'),
  ('Right', 'forward', 'Дождь вниз'),
  ('Tab', 'palette', 'Новая палитра'),
  ('Return', 'burst', 'Салют'),
  ('F2', 'alphabet', 'Новый алфавит'),
  ('BackSpace', 'erase', 'Исправление'),
  ('Home', 'reset', 'Исходный режим');
